"""
MITRE ATT&CK Behavioral Mapping Engine.
Maps observed attacker keystrokes, commands, and network payloads directly
to MITRE ATT&CK Enterprise Matrix tactics and techniques in real time.
"""

from dataclasses import dataclass
from typing import List, Optional
import re

@dataclass
class MitreMapping:
    tactic: str
    technique_id: str
    technique_name: str
    confidence: float
    description: str

class MitreMapper:
    def __init__(self):
        self._rules = [
            (
                r"\b(whoami|id|groups)\b",
                "Discovery", "T1033", "System Owner/User Discovery", 0.95,
                "Attacker is enumerating current user context and permission level."
            ),
            (
                r"\b(uname -a|cat /etc/\*release|hostname|ver|sysinfo)\b",
                "Discovery", "T1082", "System Information Discovery", 0.95,
                "Attacker is profiling OS architecture and kernel version."
            ),
            (
                r"\b(cat /etc/passwd|getent passwd|net user)\b",
                "Discovery", "T1087.001", "Account Discovery: Local Account", 0.90,
                "Attacker is listing local system accounts."
            ),
            (
                r"\b(cat /etc/shadow|unshadow|john|hashcat)\b",
                "Credential Access", "T1003.008", "OS Credential Dumping: /etc/passwd and /etc/shadow", 0.99,
                "Attacker attempted to read or dump local password hashes."
            ),
            (
                r"\b(169\.254\.169\.254|latest/meta-data)\b",
                "Credential Access", "T1552.005", "Cloud Instance Metadata API", 0.98,
                "Attacker is querying cloud instance metadata service (IMDS) for IAM credentials."
            ),
            (
                r"\b(aws s3|aws sts|aws iam|s3://)\b",
                "Collection", "T1530", "Data from Cloud Storage Object", 0.92,
                "Attacker is attempting to interact with cloud object storage or IAM."
            ),
            (
                r"\b(ps aux|ps -ef|tasklist)\b",
                "Discovery", "T1057", "Process Discovery", 0.88,
                "Attacker is enumerating running processes."
            ),
            (
                r"\b(netstat|ss -|ip a|ifconfig|arp -a|route)\b",
                "Discovery", "T1049", "System Network Connections Discovery", 0.90,
                "Attacker is mapping network interfaces and active sockets."
            ),
            (
                r"\b(find.*-perm.*4000|sudo -l|su -)\b",
                "Privilege Escalation", "T1548.003", "Sudo and Sudo Caching", 0.94,
                "Attacker is hunting for SUID binaries or checking sudo permissions."
            ),
            (
                r"\b(cat .*\.env|grep -i password|grep -i secret|cat.*aws/credentials)\b",
                "Credential Access", "T1552.001", "Credentials In Files", 0.96,
                "Attacker is searching configuration files for hardcoded secrets."
            ),
            (
                r"\b(kubectl|curl.*kubernetes|k8s)\b",
                "Discovery", "T1613", "Container and Resource Discovery", 0.89,
                "Attacker is querying the Kubernetes control plane or pod tokens."
            ),
            (
                r"\b(curl.*audit_id=|canary-)\b",
                "Defense Evasion", "T1205", "Traffic Signaling / Honeytoken Trigger", 0.99,
                "Attacker triggered an active canary honeytoken."
            ),
            (
                r"\b(rm -rf|shred|history -c)\b",
                "Defense Evasion", "T1070.004", "File Deletion", 0.85,
                "Attacker is attempting anti-forensics or log destruction."
            )
        ]

    def analyze(self, raw_command: str) -> List[MitreMapping]:
        """
        Analyzes a raw command string or request payload and returns all matched MITRE mappings.
        """
        matches = []
        for pattern, tactic, tech_id, tech_name, conf, desc in self._rules:
            if re.search(pattern, raw_command, re.IGNORECASE):
                matches.append(MitreMapping(
                    tactic=tactic,
                    technique_id=tech_id,
                    technique_name=tech_name,
                    confidence=conf,
                    description=desc
                ))
        return matches
