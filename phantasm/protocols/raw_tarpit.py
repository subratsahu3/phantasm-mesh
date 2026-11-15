"""
TCP Tarpit & Resource Exhaustion Sinkhole.
Slow-drips bytes with randomized jitter to exhaust adversary scanner threads,
connections, and automated probing swarms.
"""

import asyncio
import random
import time
from typing import Dict
from phantasm.core.session import AdversarySession

class RawTcpTarpit:
    def __init__(self, host: str, port: int, session_tracker: Dict[str, AdversarySession], event_callback):
        self.host = host
        self.port = port
        self.session_tracker = session_tracker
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
            protocol="RAW-TARPIT"
        )
        self.session_tracker[f"tarpit-{client_ip}-{client_port}"] = session
        self.event_callback("TARPIT_ENGAGED", {"session": session, "message": "Adversary scanner captured in slow-drip sinkhole"})

        try:
            # Trick scanner into waiting indefinitely
            payloads = [
                b"220 prod-mail-exchange.internal ESMTP Postfix (Ubuntu)\r\n",
                b"250-SIZE 52428800\r\n",
                b"250-VRFY\r\n",
                b"250-ETRN\r\n",
                b"250-AUTH PLAIN LOGIN\r\n"
            ]
            
            for line in payloads:
                writer.write(line)
                await writer.drain()
                await asyncio.sleep(random.uniform(1.5, 3.5))

            while True:
                # Drip 1 byte every 3 seconds
                chunk = bytes([random.randint(65, 90)])
                writer.write(chunk)
                await writer.drain()
                session.last_seen = time.time()
                await asyncio.sleep(random.uniform(2.0, 5.0))

        except (asyncio.CancelledError, ConnectionResetError, BrokenPipeError):
            pass
        finally:
            writer.close()
            await writer.wait_closed()
