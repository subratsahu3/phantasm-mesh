"""
Asynchronous HTTP Decoy Server hosting HttpChameleonHandler.
"""

import asyncio
from typing import Dict, Any
from phantasm.protocols.http_chameleon import HttpChameleonHandler

class AsyncHttpServer:
    def __init__(self, host: str, port: int, handler: HttpChameleonHandler):
        self.host = host
        self.port = port
        self.handler = handler
        self.server = None

    async def start(self):
        self.server = await asyncio.start_server(self._handle_client, self.host, self.port)
        return self.server

    async def _handle_client(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        try:
            peer = writer.get_extra_info("peername")
            client_ip = peer[0] if peer else "127.0.0.1"
            client_port = peer[1] if peer else 0

            # Read request line
            req_line = await reader.readline()
            if not req_line:
                writer.close()
                return

            req_line_str = req_line.decode("utf-8", errors="ignore").strip()
            parts = req_line_str.split()
            if len(parts) < 2:
                writer.close()
                return

            method = parts[0]
            path = parts[1]

            # Read headers
            headers = {}
            content_length = 0
            while True:
                line = await reader.readline()
                if not line or line in (b"\r\n", b"\n"):
                    break
                header_line = line.decode("utf-8", errors="ignore").strip()
                if ":" in header_line:
                    k, v = header_line.split(":", 1)
                    headers[k.strip().lower()] = v.strip()
                    if k.strip().lower() == "content-length":
                        content_length = int(v.strip())

            # Read body if present
            body = b""
            if content_length > 0:
                body = await reader.read(min(content_length, 65536))

            status_code, resp_headers, resp_bytes = await self.handler.handle_request(
                method=method,
                path=path,
                headers=headers,
                body=body,
                client_ip=client_ip,
                client_port=client_port
            )

            # Send HTTP response
            status_text = {200: "OK", 404: "Not Found", 403: "Forbidden"}.get(status_code, "OK")
            response_header_lines = [f"HTTP/1.1 {status_code} {status_text}"]
            resp_headers["Content-Length"] = str(len(resp_bytes))
            for hk, hv in resp_headers.items():
                response_header_lines.append(f"{hk}: {hv}")

            header_blob = "\r\n".join(response_header_lines) + "\r\n\r\n"
            writer.write(header_blob.encode())
            writer.write(resp_bytes)
            await writer.drain()

        except Exception:
            pass
        finally:
            writer.close()
            try:
                await writer.wait_closed()
            except Exception:
                pass
