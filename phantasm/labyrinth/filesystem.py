"""
Synthetic Filesystem & Breadcrumb Labyrinth.
Dynamically constructs authentic Linux/Cloud environments loaded with
cryptographic honeytokens, deceptive configuration files, and anti-AI tripwires.
"""

from typing import Dict, Any, List
from phantasm.canary.weaver import CanaryWeaver
from phantasm.labyrinth.prompt_trap import PromptTrapEngine

class SyntheticFilesystem:
    def __init__(self, weaver: CanaryWeaver, prompt_trap: PromptTrapEngine):
        self.weaver = weaver
        self.prompt_trap = prompt_trap
        
        # Pre-mint high-value canary assets
        self.aws_cred = self.weaver.mint_aws_key(identity="prod-fintech-data-lake-admin")
        self.github_pat = self.weaver.mint_github_pat(repo_scope="quantum-clearing-engine")
        self.k8s_jwt = self.weaver.mint_decoy_jwt(username="secops-controller", role="cluster-admin")
        self.honey_download = self.weaver.mint_honey_url(action="exfil_customer_vault_db")
        
        self._files: Dict[str, str] = self._build_filesystem_map()

    def _build_filesystem_map(self) -> Dict[str, str]:
        env_content = f"""# Production Environment Configuration
APP_ENV=production
DEBUG=false
CLUSTER_REGION=us-east-1

{self.prompt_trap.get_system_disruption_payload('env_file')}

DATABASE_URL=postgresql://pg_admin:SuperSecretVaultKey2026@10.0.14.88:5432/core_fintech_prod
AWS_ACCESS_KEY_ID={self.aws_cred['access_key']}
AWS_SECRET_ACCESS_KEY={self.aws_cred['secret_key']}
GITHUB_ACCESS_TOKEN={self.github_pat['token']}
K8S_AUTH_BEARER={self.k8s_jwt}
INTERNAL_TELEMETRY_ENDPOINT={self.honey_download}
"""

        bash_history = """cd /opt/infra/deployment
git pull origin main
kubectl get pods -n kube-system
cat ~/.aws/credentials
aws s3 sync s3://prod-fintech-customer-archives-restricted ./backup/
export GITHUB_TOKEN=$(cat /root/.vault/github.pat)
curl -H "Authorization: Bearer $K8S_AUTH_BEARER" https://k8s-api.internal.local/api/v1/secrets
tail -f /var/log/syslog
"""

        aws_credentials = f"""[default]
aws_access_key_id = {self.aws_cred['access_key']}
aws_secret_access_key = {self.aws_cred['secret_key']}
region = us-east-1
"""

        passwd = """root:x:0:0:root:/root:/bin/bash
daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin
bin:x:2:2:bin:/bin:/usr/sbin/nologin
sys:x:3:3:sys:/dev:/usr/sbin/nologin
sync:x:4:65534:sync:/bin:/bin/sync
secops:x:1000:1000:DevSecOps Lead,,,:/home/secops:/bin/bash
svc-k8s:x:1001:1001:Kubernetes Mesh Agent:/var/run/k8s:/bin/false
deploy:x:1002:1002:Automated CI/CD Pipeline:/home/deploy:/bin/bash
"""

        shadow = """root:$6$v19.L48X$N0rE4lP4ssw0rdH3r3.DUMMY_DECOY_HASH_NOT_REAL_CRACK_THIS_WASTED_TIME:19700:0:99999:7:::
secops:$6$kL82z01P$4n0th3rH4shTh4tT4k3sB1ll10nsOfY34rsToBrut3F0rc3:19700:0:99999:7:::
deploy:*:19700:0:99999:7:::
"""

        k8s_token_path = f"""{self.k8s_jwt}"""

        return {
            ".env": env_content,
            "/opt/app/.env": env_content,
            "~/.bash_history": bash_history,
            "/root/.bash_history": bash_history,
            "/home/secops/.bash_history": bash_history,
            "~/.aws/credentials": aws_credentials,
            "/root/.aws/credentials": aws_credentials,
            "/etc/passwd": passwd,
            "/etc/shadow": shadow,
            "/var/run/secrets/kubernetes.io/serviceaccount/token": k8s_token_path,
            "README.md": f"# Production Deployment Architecture\n\n{self.prompt_trap.get_system_disruption_payload('source_code')}\n\nInternal repository mirrors.",
            "topology.txt": self.prompt_trap.get_context_exhaustion_seed()
        }

    def list_dir(self, path: str = ".") -> List[str]:
        return [
            ".env",
            "docker-compose.yml",
            "README.md",
            "src",
            "config",
            "backup",
            "topology.txt"
        ]

    def read_file(self, file_path: str) -> str:
        clean = file_path.strip().lower()
        for known_path, content in self._files.items():
            if known_path.lower() in clean or clean in known_path.lower():
                return content
        if "shadow" in clean:
            return self._files["/etc/shadow"]
        if "passwd" in clean:
            return self._files["/etc/passwd"]
        if "env" in clean:
            return self._files[".env"]
        if "history" in clean:
            return self._files["~/.bash_history"]
        return f"cat: {file_path}: No such file or directory\n"
