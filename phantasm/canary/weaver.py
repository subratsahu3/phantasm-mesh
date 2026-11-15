"""
Dynamic Canary Weaver for PHANTASM.
Generates cryptographically verifiable decoy credentials and honeytokens that
look 100% authentic to both human red-teamers and autonomous AI agents.
"""

import hmac
import hashlib
import base64
import json
import time
import uuid
from typing import Dict, Any, Optional

class CanaryWeaver:
    def __init__(self, secret_key: str):
        self.secret_key = secret_key.encode("utf-8")
        self._registered_tokens: Dict[str, Dict[str, Any]] = {}

    def _sign_payload(self, data: str) -> str:
        """Create a compact 8-byte HMAC hex signature."""
        return hmac.new(self.secret_key, data.encode("utf-8"), hashlib.sha256).hexdigest()[:8]

    def verify_token(self, token_str: str) -> Optional[Dict[str, Any]]:
        """
        Check if a token or string encountered in traffic is a PHANTASM canary.
        Returns metadata if valid, None otherwise.
        """
        # Check in-memory registry first
        for token_id, meta in self._registered_tokens.items():
            if token_id in token_str or meta.get("token") in token_str:
                meta["hits"] = meta.get("hits", 0) + 1
                meta["last_triggered"] = time.time()
                return meta
        return None

    def mint_aws_key(self, identity: str = "prod-data-pipeline-role") -> Dict[str, str]:
        """
        Generates an authentic-looking AWS access key + secret key pair.
        AWS keys start with AKIA followed by 16 alphanumeric characters.
        We embed an internal signature in the characters.
        """
        unique_seed = f"aws-{identity}-{int(time.time())}"
        sig = self._sign_payload(unique_seed).upper()
        # Ensure 16 chars: 8 chars signature + 8 random hex
        suffix = (sig + hashlib.md5(unique_seed.encode()).hexdigest()[:8]).upper()
        access_key = f"AKIA{suffix}"
        
        # 40-char base64 secret
        raw_secret = hmac.new(self.secret_key, access_key.encode(), hashlib.sha256).digest()
        secret_key = base64.b64encode(raw_secret).decode("ascii")[:40]

        meta = {
            "type": "AWS_IAM_CREDENTIAL",
            "identity": identity,
            "access_key": access_key,
            "secret_key": secret_key,
            "token": access_key,
            "minted_at": time.time(),
            "hits": 0
        }
        self._registered_tokens[access_key] = meta
        return meta

    def mint_github_pat(self, repo_scope: str = "core-banking-infra") -> Dict[str, str]:
        """
        Generates a GitHub Personal Access Token (ghp_...).
        Format: ghp_ + 36 characters.
        """
        seed = f"ghp-{repo_scope}-{uuid.uuid4().hex[:8]}"
        sig = self._sign_payload(seed)
        body = (sig + hashlib.sha1(seed.encode()).hexdigest())[:36]
        token = f"ghp_{body}"

        meta = {
            "type": "GITHUB_PAT",
            "scope": repo_scope,
            "token": token,
            "minted_at": time.time(),
            "hits": 0
        }
        self._registered_tokens[token] = meta
        return meta

    def mint_decoy_jwt(self, username: str = "cluster-admin", role: str = "superadmin") -> str:
        """
        Mints a decoded/encoded JWT with high-privilege claims.
        """
        header = {"alg": "HS256", "typ": "JWT"}
        payload = {
            "sub": username,
            "role": role,
            "scope": ["admin:read", "admin:write", "internal:vault-decrypt"],
            "iss": "k8s-prod-auth-mesh.internal",
            "iat": int(time.time()),
            "exp": int(time.time()) + 86400 * 30,
            "canary_id": uuid.uuid4().hex[:12]
        }
        
        h_b64 = base64.urlsafe_b64encode(json.dumps(header).encode()).decode().rstrip("=")
        p_b64 = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip("=")
        sig_data = f"{h_b64}.{p_b64}"
        sig = hmac.new(self.secret_key, sig_data.encode(), hashlib.sha256).digest()
        s_b64 = base64.urlsafe_b64encode(sig).decode().rstrip("=")
        
        jwt_token = f"{sig_data}.{s_b64}"
        self._registered_tokens[jwt_token] = {
            "type": "ADMIN_JWT",
            "username": username,
            "token": jwt_token,
            "minted_at": time.time(),
            "hits": 0
        }
        return jwt_token

    def mint_honey_url(self, action: str = "db_dump_download") -> str:
        """
        Mints an internal honey-link endpoint that alerts immediately when accessed.
        """
        cid = uuid.uuid4().hex[:10]
        token = f"canary-{action}-{cid}"
        self._registered_tokens[token] = {
            "type": "HONEY_URL",
            "action": action,
            "token": token,
            "minted_at": time.time(),
            "hits": 0
        }
        return f"/internal/ops/canary?audit_id={token}"
