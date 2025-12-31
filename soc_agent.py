import requests
import subprocess
import time
import json
import re
import hashlib

# Configuration
LOG_FILE = "apache-logs/access.log"
OLLAMA_API = "http://localhost:11434/api/generate"
# MODEL = "llama2"  # Faster model to prevent timeouts
MODEL = "deepseek-r1:14b"  # Faster model to prevent timeouts
CONTAINER_NAME = "soc-target"
VERDICT_FILE = "verdicts.jsonl"
PROCESSED_HASHES_FILE = ".processed_hashes"  # Track processed log hashes

SYSTEM_PROMPT = """
You are an autonomous SOC AI agent.
Analyze the Apache access log and decide if the request is malicious or safe.

Threats to detect:
- Local File Inclusion (LFI) attempts (../../etc/passwd, /etc/shadow, etc.)
- SQL Injection patterns (' OR 1=1, UNION SELECT, etc.)
- XSS payloads (<script>, javascript:, etc.)

Return exactly in the format:
IP_ADDRESS - verdict_description - SAFE
or
IP_ADDRESS - verdict_description - BLOCK

Do not provide explanations outside this format.
"""

def log_verdict_to_file(log_line, verdict, ip, model_name):
    """Appends the analysis result to a JSONL file for the UI."""
    data = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "model": model_name,
        "log": log_line.strip(),
        "verdict": verdict,
        "ip": ip,
        "status": "BLOCK" if "BLOCK" in verdict else "SAFE"
    }
    with open(VERDICT_FILE, "a") as f:
        f.write(json.dumps(data) + "\n")

def block_ip_in_docker(ip):
    """Executes iptables inside the running docker container."""
    print(f"[!!!] EXECUTING BLOCK: Banning {ip} INSIDE container...")
    
    try:
        cmd = ["docker", "exec", CONTAINER_NAME, "iptables", "-I", "INPUT", "-s", ip, "-j", "DROP"]
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        print(f"[✔] IP {ip} has been successfully banned inside {CONTAINER_NAME}.")
    except subprocess.CalledProcessError as e:
        print(f"[!] Failed to ban IP (Is container running?): {e}")

def query_ollama(log_line):
    payload = {
        "model": MODEL,
        "prompt": f"{SYSTEM_PROMPT}\n\nLog Entry to Analyze:\n{log_line}",
        "stream": False
    }
    try:
        response = requests.post(OLLAMA_API, json=payload, timeout=60)  # 60 second timeout
        response.raise_for_status()
        result = response.json()
        return result['response'].strip()
    except requests.exceptions.Timeout:
        return f"N/A - AI query timed out after 60 seconds - SAFE"
    except Exception as e:
        return f"N/A - Error querying AI: {e} - SAFE"

def get_processed_hashes():
    """Get set of already processed log line hashes."""
    try:
        with open(PROCESSED_HASHES_FILE, 'r') as f:
            return set(line.strip() for line in f if line.strip())
    except FileNotFoundError:
        return set()

def mark_as_processed(log_hash):
    """Mark a log line hash as processed."""
    with open(PROCESSED_HASHES_FILE, 'a') as f:
        f.write(f"{log_hash}\n")

def get_log_hash(log_line):
    """Generate a unique hash for a log line."""
    return hashlib.md5(log_line.strip().encode()).hexdigest()

def follow_logs(file_path):
    """Follow log file and yield only new, unprocessed lines (hash-based deduplication)."""
    processed_hashes = get_processed_hashes()
    print(f"[*] Loaded {len(processed_hashes)} previously processed log entries")
    
    with open(file_path, 'r') as f:
        # Start at end of file to only process NEW entries
        f.seek(0, 2)
        print(f"[*] Monitoring for new log entries...")
        
        while True:
            line = f.readline()
            if not line:
                time.sleep(0.5)
                continue
            
            # Skip empty lines
            if not line.strip():
                continue
            
            # Check if we've already processed this exact log entry
            log_hash = get_log_hash(line)
            if log_hash in processed_hashes:
                print(f"[SKIP] Already processed hash: {log_hash[:8]}...")
                continue
            
            # CRITICAL: Mark as processed BEFORE yielding to prevent race conditions
            mark_as_processed(log_hash)
            processed_hashes.add(log_hash)
            print(f"[HASH] Added: {log_hash[:8]}... for: {line.strip()[:60]}...")
            
            yield line

def main():
    print(f"[*] SOC Agent (Docker Defense) Started. Monitoring {LOG_FILE}...")
    print(f"[*] Using Model: {MODEL}")
    print(f"[*] Target Container: {CONTAINER_NAME}")
    print(f"[*] Using hash-based deduplication to prevent duplicate processing")
    
    try:
        for log_line in follow_logs(LOG_FILE):
            print(f"\n[NEW] {log_line.strip()}")
            
            # Query Ollama AI
            ai_response = query_ollama(log_line)
            print(f"[AI] {ai_response}")
            
            # Extract verdict
            final_verdict = ai_response
            
            # Extract IP from verdict or log line
            attacker_ip = "N/A"
            if "-" in final_verdict:
                parts = final_verdict.split('-')
                if len(parts) >= 1:
                    attacker_ip = parts[0].strip()
            
            # Fallback: Extract IP from log line itself
            if attacker_ip == "N/A" or not attacker_ip:
                ip_match = re.match(r"(\d+\.\d+\.\d+\.\d+)", log_line)
                if ip_match:
                    attacker_ip = ip_match.group(1)
            
            # Log verdict to file for dashboard
            log_verdict_to_file(log_line, final_verdict, attacker_ip, MODEL)
            
            if "BLOCK" in final_verdict:
                block_ip_in_docker(attacker_ip)
                
    except KeyboardInterrupt:
        print("\n[*] Stopping SOC Agent.")

if __name__ == "__main__":
    main()
