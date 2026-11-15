"""
PHANTASM Command Line Interface (CLI).
Control and manage the active deception mesh, mint custom canaries, inspect artifacts, and run simulations.
"""

import argparse
import asyncio
import sys
import json
from pathlib import Path

from phantasm.core.config import PhantasmConfig
from phantasm.core.engine import PhantasmEngine
from phantasm.canary.weaver import CanaryWeaver
from phantasm.storage.database import TelemetryDatabase

def cmd_start(args):
    config = PhantasmConfig(
        host=args.host,
        http_port=args.http_port,
        ssh_port=args.ssh_port,
        redis_port=args.redis_port,
        tarpit_port=args.tarpit_port
    )
    engine = PhantasmEngine(config)
    try:
        asyncio.run(engine.start())
    except KeyboardInterrupt:
        print("\n[*] PHANTASM Mesh shutdown cleanly.")

def cmd_generate_canary(args):
    weaver = CanaryWeaver(secret_key=args.secret or "PHANTASM_DEFAULT_SECRET_KEY")
    print("\n--- PHANTASM CRYPTOGRAPHIC CANARY FACTORY ---")
    if args.type == "aws" or args.type == "all":
        aws = weaver.mint_aws_key(identity=args.identity)
        print("\n[+] AWS IAM Honeypot Credentials:")
        print(f"    AWS_ACCESS_KEY_ID:     {aws['access_key']}")
        print(f"    AWS_SECRET_ACCESS_KEY: {aws['secret_key']}")

    if args.type == "github" or args.type == "all":
        gh = weaver.mint_github_pat(repo_scope="core-banking-prod")
        print("\n[+] GitHub Honeypot PAT:")
        print(f"    TOKEN:                 {gh['token']}")

    if args.type == "jwt" or args.type == "all":
        jwt = weaver.mint_decoy_jwt(username="cluster-admin")
        print("\n[+] Decoy High-Privilege JWT:")
        print(f"    JWT:                   {jwt}")

    if args.type == "url" or args.type == "all":
        url = weaver.mint_honey_url(action="internal_database_leak")
        print("\n[+] Honeytoken Endpoint Trigger:")
        print(f"    URL:                   {url}\n")

def cmd_inspect(args):
    config = PhantasmConfig()
    db = TelemetryDatabase(config.db_path)
    metrics = db.get_dashboard_metrics()
    
    print("\n=======================================================")
    print("      PHANTASM ACTIVE DECEPTION THREAT METRICS         ")
    print("=======================================================")
    print(f"[*] Total Tracked Sessions : {metrics['total_sessions']}")
    print(f"[*] High-Threat Infiltrators: {metrics['high_threat_sessions']}")
    print(f"[*] Canary Tokens Tripped   : {metrics['total_canary_hits']}")
    print(f"[*] AI Agent Traps Sprung   : {metrics['total_ai_trapped']}")
    print(f"[*] Synthesized SIGMA Rules : {metrics['total_sigma_rules']}")

    rules = list(config.rules_export_dir.glob("*.yml"))
    stix = list(config.telemetry_dir.glob("*.json"))
    
    print(f"\n[*] Available SIGMA Detection Files ({len(rules)}):")
    for r in rules[:8]:
        print(f"    ├─ {r.name}")
        
    print(f"\n[*] Exported STIX 2.1 Threat Bundles ({len(stix)}):")
    for s in stix[:8]:
        print(f"    ├─ {s.name}")

    print(f"\n[*] Open Web SOC Dashboard: http://127.0.0.1:{config.http_port}/ops/dashboard\n")

def cmd_simulate(args):
    from phantasm.demo_adversary import simulate_attack
    simulate_attack(host=args.host, http_port=args.http_port, ssh_port=args.ssh_port, redis_port=args.redis_port)

def main():
    parser = argparse.ArgumentParser(description="PHANTASM Active Defense & Autonomous Deception Engine")
    subparsers = parser.add_subparsers(dest="subcommand", required=True)

    # Start
    p_start = subparsers.add_parser("start", help="Start the PHANTASM deception listeners")
    p_start.add_argument("--host", default="127.0.0.1", help="Bind IP address (default: 127.0.0.1)")
    p_start.add_argument("--http-port", type=int, default=8088, help="HTTP Chameleon port (default: 8088)")
    p_start.add_argument("--ssh-port", type=int, default=2222, help="SSH Decoy port (default: 2222)")
    p_start.add_argument("--redis-port", type=int, default=6379, help="Redis Decoy port (default: 6379)")
    p_start.add_argument("--tarpit-port", type=int, default=9000, help="Tarpit port (default: 9000)")
    p_start.set_defaults(func=cmd_start)

    # Canary generator
    p_canary = subparsers.add_parser("generate-canary", help="Mint verifiable canary honeytokens")
    p_canary.add_argument("--type", choices=["aws", "github", "jwt", "url", "all"], default="all")
    p_canary.add_argument("--identity", default="prod-finance-service", help="Identity metadata tag")
    p_canary.add_argument("--secret", default=None, help="Custom secret key")
    p_canary.set_defaults(func=cmd_generate_canary)

    # Inspect
    p_inspect = subparsers.add_parser("inspect", help="Inspect generated defense rules and telemetry")
    p_inspect.set_defaults(func=cmd_inspect)

    # Simulate
    p_sim = subparsers.add_parser("simulate", help="Launch the automated adversary simulation")
    p_sim.add_argument("--host", default="127.0.0.1", help="Target host (default: 127.0.0.1)")
    p_sim.add_argument("--http-port", type=int, default=8088, help="Target HTTP port (default: 8088)")
    p_sim.add_argument("--ssh-port", type=int, default=2222, help="Target SSH port (default: 2222)")
    p_sim.add_argument("--redis-port", type=int, default=6379, help="Target Redis port (default: 6379)")
    p_sim.set_defaults(func=cmd_simulate)

    args = parser.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
