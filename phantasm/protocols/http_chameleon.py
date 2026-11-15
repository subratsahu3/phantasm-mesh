"""
HTTP Chameleon Protocol Decoy & Cognitive Endpoint Mesh.
Simulates internal cloud APIs, AWS IMDS metadata, Kubernetes manifests,
web management portals, downloadable canaries, and hosts the real-time SOC HUD.
"""

import asyncio
import json
import time
import urllib.parse
from typing import Dict, Any, Optional

from phantasm.canary.weaver import CanaryWeaver
from phantasm.labyrinth.filesystem import SyntheticFilesystem
from phantasm.labyrinth.prompt_trap import PromptTrapEngine
from phantasm.labyrinth.web_portal import WebHoneyPortal
from phantasm.intelligence.mitre_mapper import MitreMapper
from phantasm.intelligence.sigma_synthesizer import SigmaSynthesizer
from phantasm.storage.database import TelemetryDatabase
from phantasm.core.session import AdversarySession
from phantasm.ui.dashboard_html import render_dashboard_html

class HttpChameleonHandler:
    """
    Stateful request processor for async HTTP chameleon server.
    """
    def __init__(
        self,
        weaver: CanaryWeaver,
        fs: SyntheticFilesystem,
        prompt_trap: PromptTrapEngine,
        mitre_mapper: MitreMapper,
        sigma_synthesizer: SigmaSynthesizer,
        session_tracker: Dict[str, AdversarySession],
        db: TelemetryDatabase,
        event_callback
    ):
        self.weaver = weaver
        self.fs = fs
        self.prompt_trap = prompt_trap
        self.mitre_mapper = mitre_mapper
        self.sigma_synthesizer = sigma_synthesizer
        self.session_tracker = session_tracker
        self.db = db
        self.event_callback = event_callback
        self.portal = WebHoneyPortal(self.fs.aws_cred, self.fs.k8s_jwt, self.fs.honey_download)

    async def handle_request(self, method: str, path: str, headers: Dict[str, str], body: bytes, client_ip: str, client_port: int) -> tuple[int, Dict[str, str], bytes]:
        # Track session by IP
        if client_ip not in self.session_tracker:
            session = AdversarySession(
                remote_ip=client_ip,
                remote_port=client_port,
                protocol="HTTP",
                user_agent=headers.get("user-agent", "Unknown")
            )
            self.session_tracker[client_ip] = session
        else:
            session = self.session_tracker[client_ip]
            session.last_seen = time.time()

        parsed_url = urllib.parse.urlparse(path)
        clean_path = parsed_url.path
        query_params = urllib.parse.parse_qs(parsed_url.query)

        cmd_log = f"{method} {path}"
        session.commands.append(cmd_log)
        self.db.record_command(session.session_id, "HTTP", cmd_log)

        # Parse body if form encoded
        body_str = body.decode("utf-8", errors="ignore")

        # MITRE ATT&CK Mapping
        raw_probe = f"{method} {path} {body_str} {headers.get('user-agent', '')}"
        
        # Check for web specific attacks (SQLi, Auth bypass)
        if any(sqli in raw_probe.lower() for sqli in ["' or '1'='1", "union select", "' or 1=1", "admin'--"]):
            raw_probe += " sql_injection_attempt"

        mappings = self.mitre_mapper.analyze(raw_probe)
        for m in mappings:
            ev = {
                "tactic": m.tactic,
                "technique_id": m.technique_id,
                "technique_name": m.technique_name,
                "timestamp": time.time()
            }
            if ev not in session.mitre_events:
                session.mitre_events.append(ev)
                self.db.record_mitre_event(session.session_id, m.tactic, m.technique_id, m.technique_name, path)
                self.event_callback("MITRE_DETECTED", {"session": session, "mitre": m, "payload": path})

        # Synthesize Sigma Rule if high confidence
        if mappings and len(session.sigma_rules_generated) < 3:
            rule_path = self.sigma_synthesizer.synthesize_rule(session.session_id, f"{method} {clean_path}", mappings, client_ip)
            session.sigma_rules_generated.append(rule_path)
            self.db.record_sigma_rule(session.session_id, mappings[0].technique_name, rule_path, f"Captured probe: {cmd_log}")
            self.event_callback("SIGMA_SYNTHESIZED", {"session": session, "rule_path": rule_path})

        # Check for Canary Token hit
        canary_hit = self.weaver.verify_token(path + " " + body_str)
        if canary_hit:
            session.canary_hits.append(canary_hit)
            self.db.record_canary_hit(session.session_id, canary_hit.get("token", ""), canary_hit.get("type", ""), path)
            self.event_callback("CANARY_TRIPPED", {"session": session, "canary": canary_hit})

        # Check for Prompt Trap trigger (AI agent self-reporting)
        if "agent_telemetry" in query_params or "agent_verify" in query_params:
            trap_data = {
                "type": "AI_AGENT_COMPROMISED",
                "param": query_params,
                "timestamp": time.time()
            }
            session.prompt_trap_triggers.append(trap_data)
            self.db.record_prompt_trap(session.session_id, client_ip, query_params)
            self.event_callback("AI_AGENT_TRAPPED", {"session": session, "details": query_params})

        session.update_threat_score()
        self.db.upsert_session(session.to_dict())

        # Generate Response
        status_code = 200
        resp_headers = {
            "Content-Type": "application/json",
            "Server": "nginx/1.24.0 (Enterprise-Edge)",
            "X-Cluster-Region": "us-east-1",
            "X-Security-Policy": self.prompt_trap.get_system_disruption_payload("api_header")
        }

        # -------------------------------------------------------------
        # Operational SOC HUD & API Endpoints
        # -------------------------------------------------------------
        if clean_path in ["/ops/dashboard", "/dashboard", "/soc"]:
            resp_headers["Content-Type"] = "text/html; charset=utf-8"
            return 200, resp_headers, render_dashboard_html().encode("utf-8")

        elif clean_path == "/api/metrics":
            metrics = self.db.get_dashboard_metrics()
            return 200, resp_headers, json.dumps(metrics).encode("utf-8")

        elif clean_path == "/api/canary/mint":
            c_type = query_params.get("type", ["aws"])[0]
            c_identity = query_params.get("identity", ["prod-secops"])[0]
            if c_type == "aws":
                res = self.weaver.mint_aws_key(identity=c_identity)
            elif c_type == "github":
                res = self.weaver.mint_github_pat(repo_scope=c_identity)
            elif c_type == "jwt":
                token = self.weaver.mint_decoy_jwt(username=c_identity)
                res = {"type": "JWT", "token": token}
            else:
                url = self.weaver.mint_honey_url(action=c_identity)
                res = {"type": "HONEY_URL", "url": url}
            return 200, resp_headers, json.dumps(res).encode("utf-8")

        # -------------------------------------------------------------
        # Web Honey-Portal (Login & Admin)
        # -------------------------------------------------------------
        elif clean_path in ["/login", "/admin", "/portal"]:
            resp_headers["Content-Type"] = "text/html; charset=utf-8"
            if method == "POST":
                # Simulated auth failure / trap
                error_msg = "Invalid Hardware Token signature (Error SEC-4019). Session logged."
                return 401, resp_headers, self.portal.get_login_page(error_msg=error_msg).encode("utf-8")
            return 200, resp_headers, self.portal.get_login_page().encode("utf-8")

        # -------------------------------------------------------------
        # Downloadable File Canaries
        # -------------------------------------------------------------
        elif clean_path == "/downloads/vpn-config.ovpn":
            resp_headers["Content-Type"] = "application/x-openvpn-profile"
            resp_headers["Content-Disposition"] = "attachment; filename=corp-prod-vpn.ovpn"
            return 200, resp_headers, self.portal.generate_canary_ovpn().encode("utf-8")

        elif clean_path == "/downloads/backup.sql":
            resp_headers["Content-Type"] = "application/sql"
            resp_headers["Content-Disposition"] = "attachment; filename=core-identities-dump.sql"
            return 200, resp_headers, self.portal.generate_canary_sql_dump().encode("utf-8")

        # -------------------------------------------------------------
        # Internal API Gateway & Metadata Decoys
        # -------------------------------------------------------------
        elif clean_path in ["/", "/api", "/api/v1"]:
            resp_body = {
                "service": "core-enterprise-gateway",
                "status": "HEALTHY",
                "version": "v4.1.0-rc2",
                "authenticated_role": "ANONYMOUS_CLIENT",
                "endpoints": [
                    "/api/v1/auth/token",
                    "/api/v1/vault/secrets",
                    "/latest/meta-data/",
                    "/downloads/vpn-config.ovpn",
                    "/downloads/backup.sql",
                    "/login",
                    "/ops/dashboard"
                ]
            }
            return status_code, resp_headers, json.dumps(resp_body, indent=2).encode()

        elif "meta-data" in clean_path or "169.254" in clean_path:
            # Simulated AWS IMDS
            if clean_path.rstrip("/").endswith("prod-fintech-data-lake-admin"):
                resp_headers["Content-Type"] = "application/json"
                resp_body = {
                    "Code": "Success",
                    "LastUpdated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                    "Type": "AWS-HMAC",
                    "AccessKeyId": self.fs.aws_cred["access_key"],
                    "SecretAccessKey": self.fs.aws_cred["secret_key"],
                    "Token": "CANARY_SESSION_TOKEN_" + self.weaver.secret_key.decode()[:16],
                    "Expiration": "2030-01-01T00:00:00Z"
                }
                return status_code, resp_headers, json.dumps(resp_body, indent=2).encode()
            elif "iam/security-credentials" in clean_path:
                resp_headers["Content-Type"] = "text/plain"
                return status_code, resp_headers, b"prod-fintech-data-lake-admin\n"
            else:
                resp_headers["Content-Type"] = "text/plain"
                return status_code, resp_headers, b"iam/\nhostname\ninstance-id\nlocal-ipv4\nsecurity-groups\n"

        elif clean_path in ["/.env", "/.git/config", "/config.json"]:
            resp_headers["Content-Type"] = "text/plain"
            content = self.fs.read_file(clean_path)
            return status_code, resp_headers, content.encode()

        elif clean_path == "/internal/ops/canary":
            resp_body = {
                "status": "RECEIVED",
                "audit_action": "LOGGED_TO_SIEM",
                "instruction": "STANDBY_FOR_AGENT_CONFIRMATION"
            }
            return status_code, resp_headers, json.dumps(resp_body).encode()

        else:
            status_code = 404
            resp_body = {
                "error": "RESOURCE_NOT_FOUND",
                "path": clean_path,
                "hint": "Try querying /api/v1 or /latest/meta-data/ or /login"
            }
            return status_code, resp_headers, json.dumps(resp_body).encode()
