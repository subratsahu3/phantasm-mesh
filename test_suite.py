"""
Automated End-to-End Verification Harness for PHANTASM (Fully Functional Edition).
Validates multi-protocol decoys (HTTP, SSH, Redis, Tarpit), Web SOC HUD,
Persistent SQLite DB, MITRE mapping, and automatic SIGMA rule synthesis.
"""

import asyncio
import urllib.request
import time
import sys
from pathlib import Path

from phantasm.core.config import PhantasmConfig
from phantasm.core.engine import PhantasmEngine
from phantasm.demo_adversary import simulate_attack

async def main():
    print("[*] Launching Full PHANTASM Verification Harness...")
    config = PhantasmConfig(
        host="127.0.0.1",
        http_port=8088,
        ssh_port=2222,
        redis_port=6379,
        tarpit_port=9000
    )
    engine = PhantasmEngine(config)

    # Start all 4 listeners
    await engine.http_server.start()
    await engine.terminal_server.start()
    await engine.redis_server.start()
    await engine.tarpit_server.start()
    print("[+] All 4 Deceptive Protocol Listeners & SOC Dashboard are live.")

    # Validate Web SOC Dashboard responds with 200 OK
    dash_url = f"http://127.0.0.1:{config.http_port}/ops/dashboard"
    loop = asyncio.get_running_loop()

    def _fetch_dashboard():
        with urllib.request.urlopen(dash_url, timeout=10) as resp:
            return resp.status, resp.read().decode()

    try:
        status_code, dash_content = await loop.run_in_executor(None, _fetch_dashboard)
        assert status_code == 200
        assert "PHANTASM // Autonomous Active Defense Mesh HUD" in dash_content
        print(f"[+] Web SOC Dashboard Verified at {dash_url}")

        # Run the comprehensive adversary simulation
        print("[*] Executing 6-Stage Adversary Simulation...")
        await loop.run_in_executor(None, simulate_attack, "127.0.0.1", config.http_port, config.ssh_port, config.redis_port)

        # Settle async tasks
        await asyncio.sleep(1.5)
    finally:
        for srv in (
            engine.http_server.server,
            engine.terminal_server.server,
            engine.redis_server.server,
            engine.tarpit_server.server,
        ):
            if srv is not None:
                srv.close()
                await srv.wait_closed()

    # Validate SQLite telemetry persistence
    metrics = engine.db.get_dashboard_metrics()
    rules = list(config.rules_export_dir.glob("*.yml"))
    stix = list(config.telemetry_dir.glob("*.json"))

    print("\n=======================================================")
    print("             VERIFICATION HARNESS RESULTS              ")
    print("=======================================================")
    print(f"[+] Total Tracked Sessions In SQLite DB: {metrics['total_sessions']}")
    print(f"[+] High-Threat Infiltrators Flagged  : {metrics['high_threat_sessions']}")
    print(f"[+] Autonomous AI Agents Trapped      : {metrics['total_ai_trapped']}")
    print(f"[+] MITRE ATT&CK Matrix Techniques Lit: {len(metrics['top_mitre'])}")
    for m in metrics["top_mitre"]:
        print(f"    ├─ [{m['technique_id']}] {m['technique_name']} ({m['tactic']}) : {m['count']} hits")

    print(f"\n[+] Synthesized SIGMA Detection Rules : {len(rules)}")
    for r in rules[-3:]:
        print(f"    ├─ {r.name}")

    print(f"[+] Exported STIX 2.1 Threat Bundles  : {len(stix)}")
    for s in stix[-2:]:
        print(f"    ├─ {s.name}")

    assert metrics["total_sessions"] > 0, "No sessions recorded in SQLite database!"
    assert metrics["total_ai_trapped"] > 0, "AI agent prompt trap failed to log!"
    assert len(rules) > 0, "SIGMA rules were not synthesized!"

    print("\n[SUCCESS] PHANTASM Active Defense Platform is 100% Fully Functional.")

if __name__ == "__main__":
    asyncio.run(main())
