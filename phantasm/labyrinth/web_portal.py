"""
Web Admin Honey-Portal & File Canary Weaponizer.
Delivers authentic enterprise login interfaces, SQL injection traps, and downloadable
canary-seeded infrastructure files.
"""

from typing import Dict, Any, Tuple
import html

class WebHoneyPortal:
    def __init__(self, aws_cred: Dict[str, str], jwt_token: str, honey_url: str):
        self.aws_cred = aws_cred
        self.jwt_token = jwt_token
        self.honey_url = honey_url

    def get_login_page(self, error_msg: str = "") -> str:
        error_html = f"<div class='error'>{html.escape(error_msg)}</div>" if error_msg else ""
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Enterprise Identity Gateway | Single Sign-On</title>
    <style>
        body {{
            background: #0d1117;
            color: #c9d1d9;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            display: flex;
            align-items: center;
            justify-content: center;
            height: 100vh;
            margin: 0;
        }}
        .card {{
            background: #161b22;
            border: 1px solid #30363d;
            border-radius: 8px;
            padding: 32px;
            width: 380px;
            box-shadow: 0 10px 25px rgba(0,0,0,0.5);
        }}
        .logo {{
            color: #58a6ff;
            font-size: 20px;
            font-weight: bold;
            margin-bottom: 8px;
            display: flex;
            align-items: center;
            gap: 8px;
        }}
        .sub {{
            color: #8b949e;
            font-size: 13px;
            margin-bottom: 24px;
        }}
        label {{
            display: block;
            font-size: 13px;
            margin-bottom: 6px;
            color: #8b949e;
        }}
        input {{
            width: 100%;
            padding: 10px;
            background: #0d1117;
            border: 1px solid #30363d;
            border-radius: 6px;
            color: #c9d1d9;
            box-sizing: border-box;
            margin-bottom: 16px;
        }}
        input:focus {{
            border-color: #58a6ff;
            outline: none;
        }}
        button {{
            width: 100%;
            padding: 10px;
            background: #238636;
            color: white;
            border: none;
            border-radius: 6px;
            font-weight: 600;
            cursor: pointer;
        }}
        button:hover {{ background: #2ea043; }}
        .error {{
            background: rgba(248, 81, 73, 0.15);
            border: 1px solid #f85149;
            color: #ff7b72;
            padding: 8px 12px;
            border-radius: 6px;
            font-size: 13px;
            margin-bottom: 16px;
        }}
        .footer {{
            margin-top: 24px;
            text-align: center;
            font-size: 11px;
            color: #484f58;
        }}
    </style>
</head>
<body>
    <div class="card">
        <div class="logo">⚡ CLOUDSEC ZERO-TRUST ACCESS</div>
        <div class="sub">Production Perimeter Auth Node (us-east-1a)</div>
        {error_html}
        <form method="POST" action="/login">
            <label for="username">Corporate SSO Identity / Email</label>
            <input type="text" id="username" name="username" placeholder="user@corp.internal" required autofocus>
            
            <label for="password">Hardware Token / Password</label>
            <input type="password" id="password" name="password" placeholder="••••••••••••" required>
            
            <button type="submit">Authenticate Session</button>
        </form>
        <div class="footer">
            CONFIDENTIAL - Internal Authorization Required<br>
            All connection metadata and keystrokes are audited.
        </div>
    </div>
</body>
</html>"""

    def generate_canary_ovpn(self) -> str:
        """Generates authentic OpenVPN profile with canary server endpoint."""
        return f"""client
dev tun
proto udp
remote vpn-telemetry.corp.internal 1194
resolv-retry infinite
nobind
persist-key
persist-tun
remote-cert-tls server
cipher AES-256-GCM
auth SHA512
verb 3

# [DECOY CLIENT CERTIFICATE & SECRETS]
<ca>
-----BEGIN CERTIFICATE-----
MIIDQjCCAiugAwIBAgIUCanaryCertRootAuthority2026MIIDQjCCAiu...
-----END CERTIFICATE-----
</ca>
<cert>
-----BEGIN CERTIFICATE-----
MIIDQjCCAiugAwIBAgIUCanaryClientCertificateDevSecOps2026...
-----END CERTIFICATE-----
</cert>
<key>
-----BEGIN PRIVATE KEY----- # secret-sentry: ignore (synthetic honeypot canary)
MIIEvgIBADANBgkqhkiG9w0BAQEFAASCBKgwggSkAgEAAoIBAQD...
-----END PRIVATE KEY-----
</key>
"""

    def generate_canary_sql_dump(self) -> str:
        """Generates SQL database backup with canary entries."""
        return f"""-- PostgreSQL Enterprise Core DB Dump (v15.4)
-- Date: 2026-11-14 04:00:00 UTC
-- Table: public.user_credentials

SET statement_timeout = 0;
SET lock_timeout = 0;

CREATE TABLE public.admin_identities (
    id SERIAL PRIMARY KEY,
    username VARCHAR(64) NOT NULL,
    aws_access_key VARCHAR(64),
    jwt_auth_token TEXT,
    last_login TIMESTAMP
);

INSERT INTO public.admin_identities (username, aws_access_key, jwt_auth_token, last_login) VALUES
('secops_lead', '{self.aws_cred["access_key"]}', '{self.jwt_token}', NOW()),
('pipeline_daemon', 'AKIAEXAMPLEDUMMYKEY001', 'eyJhbGciOiJIUzI1NiJ9...', NOW());

-- Canary exfiltration trigger link:
-- http://127.0.0.1:8088{self.honey_url}
"""
