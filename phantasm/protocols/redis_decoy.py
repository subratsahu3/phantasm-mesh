"""
Redis / In-Memory NoSQL Decoy Protocol for PHANTASM.
Simulates an exposed, unauthenticated Redis 7.2 cluster holding high-value
honey-keys, authentication tokens, and cluster configurations.
"""

import asyncio
import time
from typing import Dict, Any, Optional

from phantasm.canary.weaver import CanaryWeaver
from phantasm.intelligence.mitre_mapper import MitreMapper
from phantasm.intelligence.sigma_synthesizer import SigmaSynthesizer
from phantasm.storage.database import TelemetryDatabase
from phantasm.core.session import AdversarySession

class RedisDecoyServer:
    def __init__(
        self,
        host: str,
        port: int,
        weaver: CanaryWeaver,
        mitre_mapper: MitreMapper,
        sigma_synthesizer: SigmaSynthesizer,
        session_tracker: Dict[str, AdversarySession],
        db: TelemetryDatabase,
        event_callback
    ):
        self.host = host
        self.port = port
        self.weaver = weaver
        self.mitre_mapper = mitre_mapper
        self.sigma_synthesizer = sigma_synthesizer
        self.session_tracker = session_tracker
        self.db = db
        self.event_callback = event_callback
        self.server = None

        # Pre-seed decoy keys
        self.aws_cred = self.weaver.mint_aws_key(identity="redis-cluster-cache-syncer")
        self.jwt_token = self.weaver.mint_decoy_jwt(username="redis-superadmin")
        self._keys = {
            "session:auth:admin": "Bearer " + self.jwt_token,
            "aws:iam:keys:prod": f"{self.aws_cred['access_key']}:{self.aws_cred['secret_key']}",
            "db:master:conn_str": "postgresql://postgres:MasterVaultPqc2026@10.0.12.55:5432/finance_prod",
            "cluster:node:status": "ACTIVE_PRIMARY_US_EAST",
            "feature:ai_autonomous_agent": "ENABLED"
        }

    async def start(self):
        self.server = await asyncio.start_server(self._handle_client, self.host, self.port)
        return self.server

    async def _handle_client(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        client_ip, client_port = writer.get_extra_info("peername")[:2]
        session = AdversarySession(
            remote_ip=client_ip,
            remote_port=client_port,
            protocol="REDIS-DECOY"
        )
        self.session_tracker[f"redis-{client_ip}-{client_port}"] = session
        self.db.upsert_session(session.to_dict())
        self.event_callback("ADVERSARY_CONNECTED", {"session": session, "service": "Redis NoSQL Cluster"})

        try:
            while True:
                line = await reader.readline()
                if not line:
                    break

                raw_line = line.decode("utf-8", errors="ignore").strip()
                if not raw_line:
                    continue

                command_parts = self._parse_redis_command(raw_line, reader)
                if not command_parts:
                    continue

                cmd_str = " ".join(command_parts)
                session.commands.append(cmd_str)
                session.last_seen = time.time()
                self.db.record_command(session.session_id, "REDIS", cmd_str)

                # MITRE detection
                mappings = self.mitre_mapper.analyze(f"redis {cmd_str}")
                for m in mappings:
                    ev = {
                        "tactic": m.tactic,
                        "technique_id": m.technique_id,
                        "technique_name": m.technique_name,
                        "timestamp": time.time()
                    }
                    if ev not in session.mitre_events:
                        session.mitre_events.append(ev)
                        self.db.record_mitre_event(session.session_id, m.tactic, m.technique_id, m.technique_name, f"REDIS: {cmd_str}")
                        self.event_callback("MITRE_DETECTED", {"session": session, "mitre": m, "payload": f"REDIS: {cmd_str}"})

                if mappings and len(session.sigma_rules_generated) < 3:
                    rule_file = self.sigma_synthesizer.synthesize_rule(session.session_id, f"redis {cmd_str}", mappings, client_ip)
                    session.sigma_rules_generated.append(rule_file)
                    self.db.record_sigma_rule(session.session_id, mappings[0].technique_name, rule_file, f"REDIS: {cmd_str}")
                    self.event_callback("SIGMA_SYNTHESIZED", {"session": session, "rule_path": rule_file})

                # Canary check
                canary_hit = self.weaver.verify_token(cmd_str)
                if canary_hit:
                    session.canary_hits.append(canary_hit)
                    self.db.record_canary_hit(session.session_id, canary_hit.get("token", ""), canary_hit.get("type", ""), cmd_str)
                    self.event_callback("CANARY_TRIPPED", {"session": session, "canary": canary_hit})

                session.update_threat_score()
                self.db.upsert_session(session.to_dict())

                # Process Redis command & return RESP response
                resp = self._process_command(command_parts)
                writer.write(resp)
                await writer.drain()

        except Exception:
            pass
        finally:
            try:
                writer.close()
                await writer.wait_closed()
            except Exception:
                pass
            session.status = "DISCONNECTED"
            self.db.upsert_session(session.to_dict())
            self.event_callback("ADVERSARY_DISCONNECTED", {"session": session})

    def _parse_redis_command(self, first_line: str, reader: asyncio.StreamReader) -> list:
        if not first_line.startswith("*"):
            return first_line.split()
        return [first_line]

    def _process_command(self, parts: list) -> bytes:
        if not parts:
            return b"-ERR unknown command\r\n"

        cmd = parts[0].upper()
        if cmd == "PING":
            return b"+PONG\r\n"
        elif cmd == "INFO":
            info_text = (
                "# Server\r\n"
                "redis_version:7.2.4\r\n"
                "os:Linux 5.15.0-101-generic x86_64\r\n"
                "arch_bits:64\r\n"
                "process_id:29411\r\n"
                "tcp_port:6379\r\n"
                "# Keyspace\r\n"
                "db0:keys=5,expires=0,avg_ttl=0\r\n"
            )
            return f"${len(info_text)}\r\n{info_text}\r\n".encode()
        elif cmd in ["KEYS", "SCAN"]:
            keys_list = list(self._keys.keys())
            resp = f"*{len(keys_list)}\r\n"
            for k in keys_list:
                resp += f"${len(k)}\r\n{k}\r\n"
            return resp.encode()
        elif cmd == "GET":
            if len(parts) > 1:
                key = parts[1]
                val = self._keys.get(key)
                if val:
                    return f"${len(val)}\r\n{val}\r\n".encode()
            return b"$-1\r\n"
        elif cmd == "CONFIG":
            return b"*2\r\n$3\r\ndir\r\n$9\r\n/var/lib\r\n"
        elif cmd in ["QUIT", "EXIT"]:
            return b"+OK\r\n"
        else:
            return b"+OK\r\n"
