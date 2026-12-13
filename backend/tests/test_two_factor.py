import http.server
import json
import os
import threading

import pytest

from conftest import ADMIN_PW
from helpers import bearer

API_KEY = "test-tdm-key"
PHONE = "+7 999 111-22-33"


class FakeTDMVerify:

    def __init__(self) -> None:
        self.codes: dict[tuple[str, str], str] = {}
        self.sent_count = 0
        self._seq = 100000
        fake = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def _reply(self, status: int, payload: dict) -> None:
                body = json.dumps(payload).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_POST(self):
                length = int(self.headers.get("Content-Length") or 0)
                data = json.loads(self.rfile.read(length) or b"{}")
                if self.headers.get("X-Api-Key") != API_KEY:
                    self._reply(401, {"detail": "bad key"})
                    return
                phone = data.get("phone") or ""
                purpose = data.get("purpose") or "registration"
                if self.path == "/api/v1/codes/send":
                    fake._seq += 1
                    fake.codes[(phone, purpose)] = str(fake._seq)
                    fake.sent_count += 1
                    self._reply(200, {"status": "sent"})
                elif self.path == "/api/v1/codes/check":
                    key = (phone, purpose)
                    valid = fake.codes.get(key) == data.get("code")
                    if valid:
                        del fake.codes[key]
                    self._reply(200, {"valid": valid})
                else:
                    self._reply(404, {})

            def log_message(self, *args):
                pass

        self._server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self._server.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self._server.server_address[1]}"
        self._alive = True

    def last_code(self, phone: str, purpose: str) -> str:
        return self.codes[(phone, purpose)]

    def shutdown(self) -> None:
        if self._alive:
            self._alive = False
            self._server.shutdown()


def _set_two_factor(url: str | None) -> None:
    from app.config import get_settings

    if url is None:
        os.environ.pop("TDMVERIFY_URL", None)
        os.environ.pop("TDMVERIFY_KEY", None)
    else:
        os.environ["TDMVERIFY_URL"] = url
        os.environ["TDMVERIFY_KEY"] = API_KEY
    get_settings.cache_clear()


@pytest.fixture(scope="module")
def tdm(client):
    fake = FakeTDMVerify()
    _set_two_factor(None)
    r = client.post("/api/auth/login", data={"username": "admin", "password": ADMIN_PW})
    assert r.status_code == 200, r.text
    admin = bearer(r.json()["access_token"])
    r = client.post("/api/users",
                    json={"login": "tfuser", "password": "tfpass1", "phone": PHONE},
                    headers=admin)
    assert r.status_code == 201, r.text
    r = client.post("/api/users", json={"login": "nophone", "password": "nppass1"},
                    headers=admin)
    assert r.status_code == 201, r.text

    _set_two_factor(fake.url)
    yield fake
    _set_two_factor(None)
    fake.shutdown()


def _login(client, username, password, code=None):
    data = {"username": username, "password": password}
    if code is not None:
        data["code"] = code
    return client.post("/api/auth/login", data=data)


def test_features_flag(client, tdm):
    r = client.get("/api/auth/features")
    assert r.status_code == 200 and r.json() == {"two_factor": True}


def test_login_requires_code(client, tdm):
    r = _login(client, "tfuser", "wrong-password")
    assert r.status_code == 401
    assert tdm.sent_count == 0, "неверный пароль не тратит лимит отправок"

    r = _login(client, "tfuser", "tfpass1")
    assert r.status_code == 200 and r.json() == {"two_factor_required": True}

    r = _login(client, "tfuser", "tfpass1", code="000000")
    assert r.status_code == 401, "неверный код"

    r = _login(client, "tfuser", "tfpass1")
    assert r.json() == {"two_factor_required": True}, "повторная отправка кода"
    code = tdm.last_code(PHONE, "login")

    r = _login(client, "tfuser", "tfpass1", code=code)
    assert r.status_code == 200, r.text
    token = r.json()["access_token"]
    r = client.get("/api/auth/me", headers=bearer(token))
    assert r.status_code == 200 and r.json()["login"] == "tfuser"

    r = _login(client, "tfuser", "tfpass1", code=code)
    assert r.status_code == 401, "код одноразовый"


def test_login_without_phone_is_blocked(client, tdm):
    r = _login(client, "nophone", "nppass1")
    assert r.status_code == 403, "без телефона вход запрещён"


def test_npm_login_skips_two_factor(client, tdm):
    r = client.put("/npm/whatever/-/user/org.couchdb.user:tfuser",
                   json={"name": "tfuser", "password": "tfpass1"})
    assert r.status_code == 201 and r.json().get("token"), "npm login без второго фактора"


def test_password_reset(client, tdm):
    r = client.post("/api/auth/password-reset/send", json={"login": "nophone"})
    assert r.status_code == 400, "сброс недоступен без телефона"
    r = client.post("/api/auth/password-reset/send", json={"login": "ghost"})
    assert r.status_code == 400

    r = client.post("/api/auth/password-reset/send", json={"login": "tfuser"})
    assert r.status_code == 200 and r.json() == {"status": "sent"}

    r = _login(client, "tfuser", "tfpass1")
    login_code = tdm.last_code(PHONE, "login")
    r = client.post("/api/auth/password-reset/confirm",
                    json={"login": "tfuser", "code": login_code, "new_password": "tfpass2"})
    assert r.status_code == 401, "код для входа не подходит для сброса"

    reset_code = tdm.last_code(PHONE, "password_reset")
    r = client.post("/api/auth/password-reset/confirm",
                    json={"login": "tfuser", "code": reset_code, "new_password": "tfpass2"})
    assert r.status_code == 200, r.text

    r = _login(client, "tfuser", "tfpass1")
    assert r.status_code == 401, "старый пароль не работает"
    r = _login(client, "tfuser", "tfpass2")
    assert r.status_code == 200 and r.json() == {"two_factor_required": True}


def test_service_down_blocks_login(client, tdm):
    tdm.shutdown()
    r = _login(client, "tfuser", "tfpass2")
    assert r.status_code == 503, "TDMVerify недоступен -> вход закрыт"
    r = client.put("/npm/whatever/-/user/org.couchdb.user:tfuser",
                   json={"name": "tfuser", "password": "tfpass2"})
    assert r.status_code == 201, "npm login работает и при лежащем TDMVerify"
