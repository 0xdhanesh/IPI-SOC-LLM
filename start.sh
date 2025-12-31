#!/bin/bash

echo "🚀 SOC AI Lab - Startup Script"
echo "==============================="

# Function to print status
print_status() {
    echo -e "\n[*] $1"
}

# Function to print success
print_success() {
    echo -e "✅ $1"
}

# 1. Start Docker container
print_status "Starting Docker container..."
docker-compose up -d && print_success "Docker container started"
sleep 2

# 2. Clear any existing iptables rules
print_status "Ensuring no IP bans are present..."
docker exec soc-target iptables -F INPUT 2>/dev/null && print_success "iptables cleared"

# 3. Start SOC Agent
print_status "Starting SOC Agent..."
cd "$(dirname "$0")"
source venv/bin/activate
nohup python soc_agent.py > soc_agent.log 2>&1 &
SOC_PID=$!
sleep 2
if ps -p $SOC_PID > /dev/null; then
    print_success "SOC Agent started (PID: $SOC_PID)"
else
    echo "❌ Failed to start SOC Agent - check soc_agent.log"
fi

# 4. Start Dashboard
print_status "Starting Dashboard..."
nohup python dashboard.py > dashboard.log 2>&1 &
DASH_PID=$!
sleep 2
if ps -p $DASH_PID > /dev/null; then
    print_success "Dashboard started (PID: $DASH_PID)"
else
    echo "❌ Failed to start Dashboard - check dashboard.log"
fi

echo -e "\n✨ System is ready!"
echo ""
echo "📍 Access Points:"
echo "   Vulnerable App: http://localhost:8899/vuln.php?page=welcome"
echo "   Dashboard:      http://localhost:1199"
echo "   Ollama API:     http://localhost:11434"
echo ""
echo "📊 Monitor Services:"
echo "   SOC Agent logs:  tail -f soc_agent.log"
echo "   Dashboard logs:  tail -f dashboard.log"
echo "   Docker logs:     docker logs -f soc-target"
echo ""
echo "🛑 To stop and reset:"
echo "   ./cleanup.sh"
