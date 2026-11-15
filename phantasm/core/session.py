"""
Session Tracking & Threat Attribution State.
Maintains stateful operational context on all adversaries interacting with the mesh.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
import time
import uuid

@dataclass
class AdversarySession:
    session_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    remote_ip: str = "127.0.0.1"
    remote_port: int = 0
    protocol: str = "HTTP"
    user_agent: str = "Unknown"
    authenticated_user: Optional[str] = None
    start_time: float = field(default_factory=time.time)
    last_seen: float = field(default_factory=time.time)
    
    commands: List[str] = field(default_factory=list)
    mitre_events: List[Dict[str, Any]] = field(default_factory=list)
    canary_hits: List[Dict[str, Any]] = field(default_factory=list)
    prompt_trap_triggers: List[Dict[str, Any]] = field(default_factory=list)
    sigma_rules_generated: List[str] = field(default_factory=list)
    threat_score: int = 10  # Initial discovery baseline

    def update_threat_score(self):
        """
        Dynamically calculates threat severity based on observed adversary sophistication.
        """
        score = 10
        score += len(self.commands) * 3
        score += len(self.canary_hits) * 25
        score += len(self.prompt_trap_triggers) * 30
        
        # Privilege escalation or credential dumping is severe
        for m in self.mitre_events:
            if m.get("tactic") in ["Credential Access", "Privilege Escalation"]:
                score += 15
            else:
                score += 5
                
        self.threat_score = min(score, 100)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "session_id": self.session_id,
            "remote_ip": self.remote_ip,
            "remote_port": self.remote_port,
            "protocol": self.protocol,
            "user_agent": self.user_agent,
            "authenticated_user": self.authenticated_user,
            "duration_seconds": round(time.time() - self.start_time, 2),
            "threat_score": self.threat_score,
            "commands_count": len(self.commands),
            "canary_hits_count": len(self.canary_hits),
            "prompt_traps_count": len(self.prompt_trap_triggers),
            "mitre_events": self.mitre_events,
            "sigma_rules_generated": self.sigma_rules_generated
        }
