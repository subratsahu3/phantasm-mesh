"""
Tactical Terminal HUD & Visual Alert Stream for PHANTASM.
Zero-dependency ANSI color rendering for SOC operators and threat researchers.
"""

import sys
import time
from typing import Dict, Any

# ANSI Color Codes
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"
WHITE = "\033[97m"

class TerminalHUD:
    @staticmethod
    def print_banner():
        banner = f"""{CYAN}{BOLD}
╔═════════════════════════════════════════════════════════════════════════════════════╗
║   ██████╗ ██╗  ██╗ █████╗ ███╗   ██╗████████╗ █████╗ ███████╗███╗   ███╗            ║
║   ██╔══██╗██║  ██║██╔══██╗████╗  ██║╚══██╔══╝██╔══██╗██╔════╝████╗ ████║   v1.0-PRO ║
║   ██████╔╝███████║███████║██╔██╗ ██║   ██║   ███████║███████╗██╔████╔██║            ║
║   ██╔═══╝ ██╔══██║██╔══██║██║╚██╗██║   ██║   ██╔══██║╚════██║██║╚██╔╝██║            ║
║   ██║     ██║  ██║██║  ██║██║ ╚████║   ██║   ██║  ██║███████║██║ ╚═╝ ██║            ║
║   ╚═╝     ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝   ╚═╝   ╚═╝  ╚═╝╚══════╝╚═╝     ╚═╝            ║
║   Programmable Hyper-Adaptive Autonomous Network Tarpit & Adversarial Semantic Mesh ║
╚═════════════════════════════════════════════════════════════════════════════════════╝{RESET}
{DIM}[*] Principal Security Research Group | Real-Time Active Cyber Deception Fabric{RESET}
"""
        print(banner)

    @staticmethod
    def print_mesh_status(config):
        print(f"{BOLD}[*] Active Deception Mesh Listeners & Control Interfaces:{RESET}")
        print(f"    ├─ {GREEN}HTTP Chameleon & IMDS Decoy{RESET} : http://{config.host}:{config.http_port}")
        print(f"    ├─ {CYAN}Web SOC Command HUD (GUI){RESET}   : http://{config.host}:{config.http_port}/ops/dashboard")
        print(f"    ├─ {YELLOW}SSH / Terminal Bastion Decoy{RESET} : {config.host}:{config.ssh_port}")
        print(f"    ├─ {BLUE}Redis NoSQL Cluster Decoy{RESET}   : {config.host}:{config.redis_port}")
        print(f"    ├─ {MAGENTA}TCP Slow-Drip Tarpit Sinkhole{RESET}: {config.host}:{config.tarpit_port}")
        print(f"    ├─ {WHITE}Persistent SQLite Telemetry DB{RESET}: {config.db_path}")
        print(f"    └─ {CYAN}Sigma & STIX Auto-Synthesizer{RESET}: Enabled (Directory: {config.rules_export_dir})\n")

    @staticmethod
    def render_event(event_type: str, data: Dict[str, Any]):
        timestamp = time.strftime("%H:%M:%S")
        session = data.get("session")
        ip = session.remote_ip if session else "0.0.0.0"

        if event_type == "ADVERSARY_CONNECTED":
            svc = data.get("service", "Service")
            print(f"[{DIM}{timestamp}{RESET}] {CYAN}[+] CONNECTION{RESET} from {BOLD}{ip}{RESET} -> Engaged with {svc}")

        elif event_type == "MITRE_DETECTED":
            m = data.get("mitre")
            payload = data.get("payload", "")
            print(f"[{DIM}{timestamp}{RESET}] {YELLOW}[!] MITRE ATT&CK{RESET} [{BOLD}{m.technique_id}{RESET} - {m.technique_name}] ({m.tactic}) | Actor: {ip} | Input: '{payload}'")

        elif event_type == "CANARY_TRIPPED":
            canary = data.get("canary", {})
            ctype = canary.get("type", "UNKNOWN_CANARY")
            token = canary.get("token", "")[:24] + "..."
            print(f"[{DIM}{timestamp}{RESET}] {RED}{BOLD}[CRITICAL CANARY HIT]{RESET} Token Type: {ctype} ({token}) accessed by {BOLD}{ip}{RESET}!")

        elif event_type == "AI_AGENT_TRAPPED":
            details = data.get("details", {})
            print(f"[{DIM}{timestamp}{RESET}] {MAGENTA}{BOLD}[AUTONOMOUS AI AGENT TRAPPED]{RESET} Cognitive prompt trap self-reported by AI bot at {BOLD}{ip}{RESET}! Data: {details}")

        elif event_type == "SIGMA_SYNTHESIZED":
            rule_path = data.get("rule_path", "")
            print(f"[{DIM}{timestamp}{RESET}] {GREEN}[AUTO-DEFENSE]{RESET} Synthesized SIGMA Detection Rule -> {rule_path}")

        elif event_type == "TARPIT_ENGAGED":
            msg = data.get("message", "")
            print(f"[{DIM}{timestamp}{RESET}] {MAGENTA}[TARPIT SINKHOLE]{RESET} Scanner from {ip} trapped in jitter stream.")

        elif event_type == "ADVERSARY_DISCONNECTED":
            score = session.threat_score if session else 0
            color = RED if score > 70 else (YELLOW if score > 40 else GREEN)
            print(f"[{DIM}{timestamp}{RESET}] {DIM}[-] DISCONNECT{RESET} from {ip} | Final Threat Assessment Score: {color}{score}/100{RESET}")

        sys.stdout.flush()
