"""
Master Orchestration Engine for PHANTASM Deception Mesh.
"""

import asyncio
import time
from typing import Dict, Any, List

from phantasm.core.config import PhantasmConfig
from phantasm.core.session import AdversarySession
from phantasm.canary.weaver import CanaryWeaver
from phantasm.labyrinth.prompt_trap import PromptTrapEngine
from phantasm.labyrinth.filesystem import SyntheticFilesystem
from phantasm.intelligence.mitre_mapper import MitreMapper
from phantasm.intelligence.sigma_synthesizer import SigmaSynthesizer
from phantasm.intelligence.stix_exporter import StixExporter
from phantasm.storage.database import TelemetryDatabase
from phantasm.protocols.http_chameleon import HttpChameleonHandler
from phantasm.protocols.http_server import AsyncHttpServer
from phantasm.protocols.ssh_decoy import TerminalDecoyServer
from phantasm.protocols.redis_decoy import RedisDecoyServer
from phantasm.protocols.raw_tarpit import RawTcpTarpit
from phantasm.ui.terminal import TerminalHUD

class PhantasmEngine:
    def __init__(self, config: PhantasmConfig = None):
        self.config = config or PhantasmConfig()
        self.sessions: Dict[str, AdversarySession] = {}
        
        # Subsystems
        self.db = TelemetryDatabase(self.config.db_path)
        self.weaver = CanaryWeaver(secret_key=self.config.secret_key)
        self.prompt_trap = PromptTrapEngine(canary_callback_endpoint=f"http://{self.config.host}:{self.config.http_port}/internal/ops/canary")
        self.fs = SyntheticFilesystem(self.weaver, self.prompt_trap)
        self.mitre_mapper = MitreMapper()
        self.sigma_synthesizer = SigmaSynthesizer(self.config.rules_export_dir)
        self.stix_exporter = StixExporter(self.config.telemetry_dir)

        # Servers
        self.http_handler = HttpChameleonHandler(
            weaver=self.weaver,
            fs=self.fs,
            prompt_trap=self.prompt_trap,
            mitre_mapper=self.mitre_mapper,
            sigma_synthesizer=self.sigma_synthesizer,
            session_tracker=self.sessions,
            db=self.db,
            event_callback=self._on_event
        )
        self.http_server = AsyncHttpServer(self.config.host, self.config.http_port, self.http_handler)
        
        self.terminal_server = TerminalDecoyServer(
            host=self.config.host,
            port=self.config.ssh_port,
            weaver=self.weaver,
            fs=self.fs,
            mitre_mapper=self.mitre_mapper,
            sigma_synthesizer=self.sigma_synthesizer,
            session_tracker=self.sessions,
            db=self.db,
            event_callback=self._on_event
        )

        self.redis_server = RedisDecoyServer(
            host=self.config.host,
            port=self.config.redis_port,
            weaver=self.weaver,
            mitre_mapper=self.mitre_mapper,
            sigma_synthesizer=self.sigma_synthesizer,
            session_tracker=self.sessions,
            db=self.db,
            event_callback=self._on_event
        )

        self.tarpit_server = RawTcpTarpit(
            host=self.config.host,
            port=self.config.tarpit_port,
            session_tracker=self.sessions,
            event_callback=self._on_event
        )

    def _on_event(self, event_type: str, data: Dict[str, Any]):
        TerminalHUD.render_event(event_type, data)
        # Check if session needs STIX bundle export
        session = data.get("session")
        if session and session.threat_score >= 50:
            self.stix_exporter.export_bundle(session.to_dict())

    async def start(self):
        TerminalHUD.print_banner()
        TerminalHUD.print_mesh_status(self.config)

        await self.http_server.start()
        await self.terminal_server.start()
        await self.redis_server.start()
        await self.tarpit_server.start()

        # Keep alive
        while True:
            await asyncio.sleep(3600)
