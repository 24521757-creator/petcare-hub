import json
from pathlib import Path
from urllib.request import Request, urlopen


def load_config():
    env_file = Path(__file__).with_name(".env")
    config = {}

    for raw_line in env_file.read_text(encoding="utf-8-sig").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        key, separator, value = line.partition("=")
        if separator:
            config[key.strip()] = value.strip()

    for key in ("ODOO_URL", "ODOO_DB", "ODOO_LOGIN", "ODOO_PASSWORD"):
        if not config.get(key):
            raise ValueError(f"Thiếu {key} trong file .env")
    return config


class OdooClient:
    def __init__(self):
        config = load_config()
        self.url = config["ODOO_URL"].rstrip("/")
        self.db = config["ODOO_DB"]
        self.password = config["ODOO_PASSWORD"]

        self.uid = self._call(
            "common",
            "authenticate",
            [self.db, config["ODOO_LOGIN"], self.password, {}],
        )
        if not self.uid:
            raise RuntimeError("Đăng nhập API thất bại. Kiểm tra .env")

    def _call(self, service, method, args):
        payload = json.dumps({
            "jsonrpc": "2.0",
            "method": "call",
            "params": {"service": service, "method": method, "args": args},
            "id": 1,
        }).encode("utf-8")

        request = Request(
            f"{self.url}/jsonrpc",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request, timeout=20) as response:
            result = json.load(response)

        if "error" in result:
            raise RuntimeError(result["error"].get("message", "Lỗi Odoo"))
        return result["result"]

    def execute(self, model, method, args=None, kwargs=None):
        return self._call(
            "object",
            "execute_kw",
            [self.db, self.uid, self.password, model, method, args or [], kwargs or {}],
        )


if __name__ == "__main__":
    client = OdooClient()
    print(f"Đăng nhập API thành công. UID: {client.uid}")