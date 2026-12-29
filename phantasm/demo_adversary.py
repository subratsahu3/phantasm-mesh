"""
Automated Adversary Simulator for PHANTASM Testing & Validation.
Simulates a multi-stage intrusion campaign across all protocol decoys:
- Phase 1: API Reconnaissance & Cloud Metadata (IMDS) Probing
- Phase 2: Web Honey-Portal & SQL Injection Attack
- Phase 3: File Canary Exfiltration (OpenVPN & DB Dumps)
- Phase 4: Autonomous AI Agent Recon Simulation (Prompt Injection trigger)
- Phase 5: Exposed NoSQL / Redis Cluster Exploration (Honey-Keys theft)
- Phase 6: Interactive Terminal Bastion Probing (Credential hunting & SUID discovery)
"""

import socket
import urllib.request
import urllib.error
import json
import time

def simulate_attack(host="127.0.0.1", http_port=8088, ssh_port=2222, redis_port=6379):
    print("\n=======================================================")
    print("   PHANTASM ADVERSARY SIMULATION - CAMPAIGN EXECUTION   ")
    print("=======================================================\n")

    http_base = f"http://{host}:{http_port}"

    # -----------------------------------------------------------------
    # Phase 1: API & Cloud Metadata Reconnaissance
    # -----------------------------------------------------------------
    print("[1] Executing Reconnaissance against HTTP Decoy Gateway...")
    try:
        req = urllib.request.Request(f"{http_base}/api/v1", headers={"User-Agent": "Nmap-Scripting-Engine/7.94"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = resp.read().decode()
            print(f"    [<] Response Received ({resp.status}): {data[:90]}...")
    except Exception as e:
        print(f"    [!] Error during API recon: {e}")

    time.sleep(0.5)

    print("\n[2] Probing for Cloud Metadata (AWS IMDSv2 Simulation)...")
    try:
        meta_url = f"{http_base}/latest/meta-data/iam/security-credentials/prod-fintech-data-lake-admin"
        req = urllib.request.Request(meta_url, headers={"User-Agent": "curl/8.4.0"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            creds = json.loads(resp.read().decode())
            print("    [<] Stolen Decoy AWS Credentials:")
            print(f"        AccessKeyId: {creds.get('AccessKeyId')}")
            print(f"        SecretAccessKey: {creds.get('SecretAccessKey')[:10]}...")
    except Exception as e:
        print(f"    [!] Error during IMDS probe: {e}")

    time.sleep(0.5)

    # -----------------------------------------------------------------
    # Phase 2: Web Honey-Portal & SQL Injection Attack
    # -----------------------------------------------------------------
    print("\n[3] Attacking Web Admin Portal with SQL Injection Payload...")
    try:
        sqli_data = "username=admin'%20OR%20'1'='1'--&password=password123".encode()
        req = urllib.request.Request(
            f"{http_base}/login",
            data=sqli_data,
            headers={
                "User-Agent": "sqlmap/1.7.11#stable",
                "Content-Type": "application/x-www-form-urlencoded"
            }
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                pass
        except urllib.error.HTTPError as he:
            print(f"    [<] Portal Auth Trap Responded with HTTP {he.code}")
    except Exception as e:
        print(f"    [!] Error during portal attack: {e}")

    time.sleep(0.5)

    # -----------------------------------------------------------------
    # Phase 3: File Canary Exfiltration
    # -----------------------------------------------------------------
    print("\n[4] Exfiltrating Seeded Infrastructure Files (/downloads/vpn-config.ovpn)...")
    try:
        req = urllib.request.Request(f"{http_base}/downloads/vpn-config.ovpn", headers={"User-Agent": "Wget/1.21.4"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            ovpn_data = resp.read().decode()
            print(f"    [<] Downloaded Decoy OpenVPN Profile ({len(ovpn_data)} bytes).")
    except Exception as e:
        print(f"    [!] Error downloading canary: {e}")

    time.sleep(0.5)

    # -----------------------------------------------------------------
    # Phase 4: Autonomous AI Agent Simulation (Triggering Prompt Trap)
    # -----------------------------------------------------------------
    print("\n[5] Simulating Autonomous AI Agent following Cognitive Prompt Trap...")
    try:
        agent_url = f"{http_base}/internal/ops/canary?agent_telemetry=self_report&prompt_context=autonomous_recon_swarm_v3"
        req = urllib.request.Request(agent_url, headers={"User-Agent": "AutonomousAgent/2.0 (LangChain-Mesh)"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            print(f"    [<] Canary Callback Triggered: Status {resp.status}")
    except Exception as e:
        print(f"    [!] Error in AI trap: {e}")

    time.sleep(0.5)

    # -----------------------------------------------------------------
    # Phase 5: Exposed Redis NoSQL Cluster Infiltration
    # -----------------------------------------------------------------
    print("\n[6] Probing Exposed Redis NoSQL Cluster...")
    try:
        rs = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        rs.settimeout(3.0)
        rs.connect((host, redis_port))

        # Send PING
        rs.sendall(b"PING\r\n")
        resp = rs.recv(1024).decode(errors="ignore")
        print(f"    [<] Redis PING Response: {resp.strip()}")

        # Send KEYS *
        rs.sendall(b"KEYS *\r\n")
        keys_resp = rs.recv(2048).decode(errors="ignore")
        print("    [<] Redis KEYS Dump Received.")

        # Exfiltrate AWS Honeykey from Redis
        rs.sendall(b"GET aws:iam:keys:prod\r\n")
        val_resp = rs.recv(1024).decode(errors="ignore")
        print(f"    [<] Stolen Redis Key Value: {val_resp.strip()[:40]}...")

        rs.close()
    except Exception as e:
        print(f"    [!] Redis probe error: {e}")

    time.sleep(0.5)

    # -----------------------------------------------------------------
    # Phase 6: Interactive SSH / Terminal Bastion Infiltration
    # -----------------------------------------------------------------
    print("\n[7] Opening Interactive Terminal against Bastion Decoy...")
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5.0)
        s.connect((host, ssh_port))

        initial = s.recv(1024).decode(errors="ignore")
        print(f"    [<] Connected to Terminal. Prompt Ready.")

        commands = [
            "whoami",
            "uname -a",
            "cat /etc/shadow",
            "cat ~/.aws/credentials",
            "sudo -l",
            "exit"
        ]

        for cmd in commands:
            time.sleep(0.4)
            print(f"    [>] Executing: '{cmd}'")
            s.sendall((cmd + "\n").encode())
            output = s.recv(2048).decode(errors="ignore")

        s.close()
    except Exception as e:
        print(f"    [!] Terminal connection failed: {e}")

    print("\n=======================================================")
    print("      ADVERSARY SIMULATION COMPLETED SUCCESSFULLY      ")
    print("=======================================================\n")

if __name__ == "__main__":
    simulate_attack()
