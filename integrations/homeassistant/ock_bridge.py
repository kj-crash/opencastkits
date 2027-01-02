"""HA-local bridge credentials, with verified TLS and no credential redirects."""
import json
from pathlib import Path
from urllib.parse import urlsplit
import requests

class BridgeSession(requests.Session):
    @classmethod
    def from_app_args(cls, args):
        return cls(args.get("bridge_client_config"), args.get("bridge_ca_cert"))

    def __init__(self, client_config=None, ca_cert=None):
        super().__init__()
        config_path = Path(client_config or "/config/ock-bridge/client.json")
        config = json.loads(config_path.read_text())
        self.base=config['url'].rstrip('/')
        if not self.base.startswith('https://'): raise ValueError('Bridge requires HTTPS')
        self.verify = str(ca_cert or config_path.with_name("server.crt"))
        self.headers['Authorization']='Bearer '+config['token']
        self.trust_env=False

    def request(self, method, url, **kwargs):
        # All callers use the same configured, pinned endpoint. Never send
        # the bridge credential to the HA API or to a redirected host.
        parsed=urlsplit(url)
        target=self.base+parsed.path+('?' + parsed.query if parsed.query else '')
        kwargs['allow_redirects']=False
        return super().request(method, target, **kwargs)
