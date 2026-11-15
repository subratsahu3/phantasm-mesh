"""
STIX 2.1 Threat Intelligence Exporter for PHANTASM.
Produces standardized STIX 2.1 JSON bundles representing adversary sightings,
indicators, and observed TTPs.
"""

import json
import time
import uuid
from typing import Dict, Any, List
from pathlib import Path

class StixExporter:
    def __init__(self, export_dir: Path):
        self.export_dir = export_dir

    def export_bundle(self, session_data: Dict[str, Any]) -> str:
        """
        Exports a complete STIX 2.1 bundle for an adversary session.
        """
        bundle_id = f"bundle--{uuid.uuid4()}"
        ip_addr = session_data.get("remote_ip", "0.0.0.0")
        session_id = session_data.get("session_id", "unknown")
        
        objects = []
        
        # Indicator for Attacker IP
        ind_id = f"indicator--{uuid.uuid4()}"
        indicator = {
            "type": "indicator",
            "spec_version": "2.1",
            "id": ind_id,
            "created": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "modified": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "name": f"Malicious Actor Probe: {ip_addr}",
            "description": f"Observed adversary interacting with PHANTASM mesh node during session {session_id}.",
            "pattern": f"[ipv4-addr:value = '{ip_addr}']",
            "pattern_type": "stix",
            "valid_from": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "confidence": 90
        }
        objects.append(indicator)

        # Attack Pattern mappings
        for m in session_data.get("mitre_events", []):
            ap_id = f"attack-pattern--{uuid.uuid4()}"
            attack_pattern = {
                "type": "attack-pattern",
                "spec_version": "2.1",
                "id": ap_id,
                "name": m.get("technique_name", "Unknown Technique"),
                "external_references": [
                    {
                        "source_name": "mitre-attack",
                        "external_id": m.get("technique_id", "T0000")
                    }
                ]
            }
            objects.append(attack_pattern)

        bundle = {
            "type": "bundle",
            "id": bundle_id,
            "objects": objects
        }

        out_path = self.export_dir / f"stix_{session_id[:8]}.json"
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(bundle, f, indent=2)

        return str(out_path)
