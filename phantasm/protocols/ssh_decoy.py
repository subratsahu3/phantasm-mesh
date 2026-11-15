"""
SSH & Interactive Terminal Decoy Protocol.
Provides a realistic, high-interaction virtual pseudo-shell that captures full
adversary session telemetry, command history, and credential hunting maneuvers.
"""

import asyncio
import time
from typing import Dict, Any, Optional

from phantasm.canary.weaver import CanaryWeaver
from phantasm.labyrinth.filesystem import SyntheticFilesystem
from phantasm.intelligence.mitre_mapper import MitreMapper
from phantasm.intelligence.sigma_synthesizer import SigmaSynthesizer
from phantasm.storage.database import TelemetryDatabase
from phantasm.core.session import AdversarySession

class TerminalDecoyServer:
    def __init__(
        self,
        host: str,
        port: int,
        weaver: CanaryWeaver,
        fs: SyntheticFilesystem,
        mitre_mapper: MitreMapper,
        sigma_synthesizer: SigmaSynthesizer,
        session_tracker: Dict[str, AdversarySession],
        db: TelemetryDatabase,
        event_callback
    ):
        self.host = host
        self.port = port
        self.weaver = weaver
        self.fs = fs
        self.mitre_mapper = mitre_mapper
        self.sigma_synthesizer = sigma_synthesizer
        self.session_tracker = session_tracker
        self.db = db
        self.event_callback = event_callback
        self.server = None

    async def start(self):
        self.server = await asyncio.start_server(self._handle_client, self.host, self.port)
        return self.server

    async def _handle_client(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        client_ip, client_port = writer.get_extra_info("peername")[:2]
        
        session = AdversarySession(
            remote_ip=client_ip,
            remote_port=client_port,
            protocol="SSH-TERMINAL",
            authenticated_user="secops"
        )
        self.session_tracker[client_ip] = session
        self.db.upsert_session(session.to_dict())
        self.event_callback("ADVERSARY_CONNECTED", {"session": session, "service": "Terminal/SSH"})

        try:
            # Emulate SSH Banner negotiation / Telnet banner
            writer.write(b"SSH-2.0-OpenSSH_8.9p1 Ubuntu-3ubuntu0.6\r\n")
            await writer.drain()

            # Welcome banner with decoy environment details
            banner = (
                "\r\n"
                "===================================================================\r\n"
                "  CONFIDENTIAL INFRASTRUCTURE - STRICTLY RESTRICTED ACCESS\r\n"
                "  Host: prod-bastion-us-east-1.internal (Ubuntu 22.04 LTS)\r\n"
                "  All actions are authenticated and recorded to cloud SIEM.\r\n"
                "===================================================================\r\n\r\n"
            )
            writer.write(banner.encode())
            await writer.drain()

            prompt = b"secops@prod-bastion:~$ "
            writer.write(prompt)
            await writer.drain()

            while True:
                line = await reader.readline()
                if not line:
                    break

                cmd = line.decode("utf-8", errors="ignore").strip()
                if not cmd:
                    writer.write(prompt)
                    await writer.drain()
                    continue

                session.commands.append(cmd)
                session.last_seen = time.time()
                self.db.record_command(session.session_id, "SSH", cmd)

                # MITRE ATT&CK Mapping
                mappings = self.mitre_mapper.analyze(cmd)
                for m in mappings:
                    ev = {
                        "tactic": m.tactic,
                        "technique_id": m.technique_id,
                        "technique_name": m.technique_name,
                        "timestamp": time.time()
                    }
                    if ev not in session.mitre_events:
                        session.mitre_events.append(ev)
                        self.db.record_mitre_event(session.session_id, m.tactic, m.technique_id, m.technique_name, cmd)
                        self.event_callback("MITRE_DETECTED", {"session": session, "mitre": m, "payload": cmd})

                # Synthesize Sigma Rule
                if mappings and len(session.sigma_rules_generated) < 3:
                    rule_file = self.sigma_synthesizer.synthesize_rule(session.session_id, cmd, mappings, client_ip)
                    session.sigma_rules_generated.append(rule_file)
                    self.db.record_sigma_rule(session.session_id, mappings[0].technique_name, rule_file, cmd)
                    self.event_callback("SIGMA_SYNTHESIZED", {"session": session, "rule_path": rule_file})

                # Check Canary verification
                canary_hit = self.weaver.verify_token(cmd)
                if canary_hit:
                    session.canary_hits.append(canary_hit)
                    self.db.record_canary_hit(session.session_id, canary_hit.get("token", ""), canary_hit.get("type", ""), cmd)
                    self.event_callback("CANARY_TRIPPED", {"session": session, "canary": canary_hit})

                session.update_threat_score()
                self.db.upsert_session(session.to_dict())

                # Process command output
                output = self._execute_pseudo_command(cmd)
                writer.write(output.encode().replace(b"\n", b"\r\n"))
                writer.write(prompt)
                await writer.drain()

        except asyncio.CancelledError:
            pass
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

    def _execute_pseudo_command(self, cmd: str) -> str:
        parts = cmd.split()
        root_cmd = parts[0].lower() if parts else ""

        if root_cmd == "whoami":
            return "secops\n"
        elif root_cmd == "id":
            return "uid=1000(secops) gid=1000(secops) groups=1000(secops),27(sudo),1001(docker)\n"
        elif root_cmd == "uname":
            return "Linux prod-bastion 5.15.0-101-generic #111-Ubuntu SMP Fri Jan 16 11:23:45 UTC 2026 x86_64 GNU/Linux\n"
        elif root_cmd in ["ls", "dir"]:
            files = self.fs.list_dir()
            return "  ".join(files) + "\n"
        elif root_cmd == "pwd":
            return "/home/secops\n"
        elif root_cmd == "cat":
            if len(parts) > 1:
                return self.fs.read_file(parts[1])
            return "cat: missing file operand\n"
        elif root_cmd == "sudo":
            if "-l" in parts:
                return "Matching Defaults entries for secops on prod-bastion:\n    env_reset, mail_badpass\n\nUser secops may run the following commands:\n    (ALL : ALL) NOPASSWD: /usr/bin/docker, /usr/bin/systemctl restart *\n"
            return "sudo: 3 incorrect password attempts\n"
        elif root_cmd in ["history"]:
            return self.fs.read_file("~/.bash_history")
        elif root_cmd in ["exit", "logout", "quit"]:
            return "logout\nConnection closed by foreign host.\n"
        elif root_cmd in ["ps"]:
            return "  PID TTY          TIME CMD\n 1402 pts/0    00:00:00 bash\n 1842 pts/0    00:00:00 ps\n"
        else:
            return f"bash: {parts[0]}: command not found\n"
