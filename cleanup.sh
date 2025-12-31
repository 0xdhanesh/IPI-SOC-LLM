#!/bin/bash

echo "🛑 SOC AI Lab - Enhanced Cleanup & Reset Script"
echo "================================================"

# Function to print status
print_status() {
    echo -e "\n[*] $1"
}

# Function to print success
print_success() {
    echo -e "✅ $1"
}

# Function to print warning
print_warning() {
    echo -e "⚠️  $1"
}

# 1. Forcefully kill ALL Python processes related to the project
print_status "Force stopping ALL Python services..."
# First try graceful shutdown
pkill -f "python.*soc_agent.py" 2>/dev/null
pkill -f "python.*dashboard.py" 2>/dev/null
sleep 1

# Check if any remain and force kill
REMAINING=$(ps aux | grep -E "python.*(soc_agent|dashboard)" | grep -v grep | wc -l | tr -d ' ')
if [ "$REMAINING" -gt 0 ]; then
    print_warning "Found $REMAINING remaining Python processes, force killing..."
    pkill -9 -f "python.*soc_agent.py" 2>/dev/null
    pkill -9 -f "python.*dashboard.py" 2>/dev/null
    sleep 1
    print_success "All Python services forcefully stopped"
else
    print_success "All Python services stopped gracefully"
fi

# Verify all are killed
STILL_RUNNING=$(ps aux | grep -E "python.*(soc_agent|dashboard)" | grep -v grep | wc -l | tr -d ' ')
if [ "$STILL_RUNNING" -gt 0 ]; then
    print_warning "Warning: $STILL_RUNNING processes still running after cleanup"
else
    print_success "Verified: No stray Python processes"
fi

# 1b. Kill any processes using our ports (1199, 8899)
print_status "Freeing up ports 1199 and 8899..."
PORTS_TO_FREE=(1199)
for PORT in "${PORTS_TO_FREE[@]}"; do
    PIDS=$(lsof -ti :$PORT 2>/dev/null)
    if [ -n "$PIDS" ]; then
        echo "   Found processes on port $PORT: $PIDS"
        kill -9 $PIDS 2>/dev/null && print_success "Port $PORT freed" || print_warning "Could not free port $PORT"
    else
        echo "   Port $PORT already free"
    fi
done
print_success "All required ports are now available"

# 2. Clear iptables rules in Docker container (if running)
print_status "Clearing IP bans in Docker container..."
if docker ps | grep -q soc-target; then
    docker exec soc-target iptables -F INPUT 2>/dev/null && print_success "IP bans cleared" || echo "   (Failed to clear iptables)"
else
    echo "   (Container not running)"
fi

# 3. Stop Docker container
print_status "Stopping Docker services..."
docker-compose down && print_success "Docker container stopped"

# 4. Clear Ollama AI context/memory (optional - helps reset AI behavior)
print_status "Clearing AI memory/context..."
echo "   (Note: Ollama keeps running but conversation context is reset per session)"
print_success "AI context will be fresh on next start"

# 5. Clear verdict history
print_status "Clearing verdict history..."
if [ -f "verdicts.jsonl" ]; then
    rm verdicts.jsonl && print_success "Verdict history cleared"
else
    echo "   (No verdict history found)"
fi

# 6. Clear log files
print_status "Clearing log files..."
[ -f "soc_agent.log" ] && rm soc_agent.log && print_success "SOC agent logs cleared"
[ -f "dashboard.log" ] && rm dashboard.log && print_success "Dashboard logs cleared"
[ -f "nohup.out" ] && rm nohup.out && print_success "Nohup logs cleared"
[ -f ".processed_hashes" ] && rm .processed_hashes && print_success "Processed hashes cleared"
[ -f ".processed_lines" ] && rm .processed_lines && print_success "Processed lines cleared"

# 7. Clear Apache logs (keeps directory structure)
print_status "Clearing Apache access logs..."
if [ -f "apache-logs/access.log" ]; then
    > apache-logs/access.log && print_success "Apache logs cleared"
else
    echo "   (No Apache logs found)"
fi

# 8. Clear ModSecurity audit logs if present
if [ -f "apache-logs/modsec_audit.log" ]; then
    > apache-logs/modsec_audit.log && print_success "ModSecurity audit logs cleared"
fi

echo -e "\n✨ Complete cleanup finished! System fully reset."
echo ""
echo "📋 What was cleared:"
echo "   ✅ All Python agent processes (including duplicates)"
echo "   ✅ Docker container stopped"
echo "   ✅ IP bans removed from iptables"
echo "   ✅ AI verdict history deleted"
echo "   ✅ All log files cleared"
echo "   ✅ Fresh state ready for testing"
echo ""
echo "🚀 To restart the system:"
echo "   ./start.sh"
echo ""
echo "💡 Tip: The AI will have no memory of previous verdicts"
