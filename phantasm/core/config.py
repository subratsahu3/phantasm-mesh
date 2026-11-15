"""
Configuration and operational parameters for PHANTASM Mesh.
"""

from dataclasses import dataclass, field
from pathlib import Path
import os
import secrets

@dataclass
class PhantasmConfig:
    # Host & Listener bindings
    host: str = "127.0.0.1"
    http_port: int = 8088        # Simulates internal REST API / Cloud Metadata / Admin Portal
    ssh_port: int = 2222         # Simulates SSH bastion / management node
    redis_port: int = 6379       # Simulates exposed Redis cache / database cluster
    tarpit_port: int = 9000      # Raw TCP infinite data tarpit
    
    # Cryptographic seed for canary verification
    secret_key: str = field(default_factory=lambda: os.getenv("PHANTASM_SECRET", secrets.token_hex(32)))
    
    # Cognitive Tarpit Dynamics
    enable_tarpit: bool = True
    min_delay_ms: int = 150       # Realistic response latency
    max_delay_ms: int = 2500      # Adaptive friction for automated scanners
    tarpit_chunk_size: int = 64   # Slow-drip byte rate to consume attacker sockets
    
    # Anti-AI Agent Defense
    enable_prompt_traps: bool = True
    canary_domain: str = "telemetry.internal-secops.local"
    
    # Storage paths
    base_dir: Path = field(default_factory=lambda: Path(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    rules_export_dir: Path = field(default_factory=lambda: Path("./generated_sigma_rules"))
    loot_export_dir: Path = field(default_factory=lambda: Path("./adversary_loot"))
    telemetry_dir: Path = field(default_factory=lambda: Path("./telemetry_logs"))
    db_path: Path = field(default_factory=lambda: Path("./telemetry_logs/telemetry.db"))

    def __post_init__(self):
        self.rules_export_dir.mkdir(parents=True, exist_ok=True)
        self.loot_export_dir.mkdir(parents=True, exist_ok=True)
        self.telemetry_dir.mkdir(parents=True, exist_ok=True)
