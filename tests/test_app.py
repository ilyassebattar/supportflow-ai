import os, tempfile
from pathlib import Path
import pytest

tmp = tempfile.TemporaryDirectory()
os.environ.update(
    DEMO="1",
    DATABASE_URL="sqlite:///" + (Path(tmp.name) / "test.db").as_posix(),
    SECURE_COOKIE="0",
)
from fastapi.testclient import TestClient
import main as m
from main import app


@pytest.fixture(scope="module", autouse=True)
def setup():
    with TestClient(app):
        yield
    m.db.dispose()
    tmp.cleanup()


def client(name=""):
    h = TestClient(
        app, headers={"X-SupportFlow": "1"}, base_url="http://testserver/api/"
    )
    if name:
        assert h.post(
            "auth/login",
            json=dict(email=name + "@support.test", password="SupportFlow!26"),
        ).is_success
    return h


def test_auth():
    h = client()
    for url in ["tickets", "me", "admin", "knowledge", "export", "analytics/overview"]:
        assert h.get(url).status_code == 401
    assert h.get("health").json()["status"] == "ok"
    data = dict(name="Test", email="test@example.test", password="Complicated123")
    assert h.post("auth/register", json=data).is_success
    assert h.get("me").json()["user"]["role"] == "Client"
    assert h.patch("me", json={"name": "Alex"}).is_success
    assert h.post("auth/logout", json={}).is_success
    assert h.get("tickets").status_code == 401
    assert h.post("auth/login", json={**data, "password": "bad"}).status_code == 401
    assert TestClient(app).post("/api/auth/login", json=data).status_code == 403


def test_ticket():
    a, b, s, v = map(client, ["client", "demo6", "agent", "super"])
    assert a.get("admin").status_code == 403 and s.get("export").status_code == 403
    assert a.post("tickets", json={}).status_code == 422
    i = a.post(
        "tickets",
        json={"subject": "Ma facture", "body": "Comment retrouver ma facture PDF ?"},
    ).json()
    t = f"tickets/{i}"
    assert b.get(t).status_code == 404
    assert i not in {r["id"] for r in b.get("tickets").json()}
    assert a.patch(t, json={"status": "Résolu"}).status_code == 403
    assert (
        a.post(t + "/messages", json={"body": "test", "internal": True}).status_code
        == 403
    )
    assert a.post(t + "/suggest-reply").status_code == 403
    assert a.post(t + "/files", files={"file": ("x.pdf", b"bad")}).status_code == 422
    j = a.post(t + "/files", files={"file": ("test.txt", b"piece")}).json()
    assert b.get(f"files/{j}").status_code == 404
    assert s.get(f"files/{j}").content == b"piece"
    assert s.patch(t, json={"agent": 5}).status_code == 403
    assert s.patch(t, json={"agent": 2, "escalated": True}).is_success
    assert v.patch(t, json={"agent": 5, "escalated": False}).is_success
    assert s.patch(
        t, json={"category": "Autre", "priority": "Critique", "status": "Ouvert"}
    ).is_success
    r = s.get(t).json()
    assert r["due"] - r["created"] == 7200 and r["prediction"]["confidence"] > 0
    assert "prediction" not in a.get(t).json()
    assert s.post(t + "/messages", json={"internal": True, "body": "SECRET"}).is_success
    assert "SECRET" not in a.get(t).text and "SECRET" in s.get(t).text
    assert not a.get(t).json()["first_reply"]
    ai = s.post(t + "/suggest-reply").json()
    assert ai["reply"] and ai["sources"][0]["passage"] in ai["reply"]
    assert s.post(
        t + "/feedback", json={"suggestion": ai["id"], "feedback": "Rejetée"}
    ).is_success
    ai = s.post(t + "/suggest-reply").json()
    assert s.post(
        t + "/messages", json={"body": ai["reply"] + " Merci", "suggestion": ai["id"]}
    ).is_success
    assert a.get(t).json()["first_reply"]
    assert s.patch(t, json={"status": "En attente"}).status_code == 422
    assert s.patch(t, json={"status": "En attente", "body": "Précision"}).is_success
    assert a.post(t + "/messages", json={"body": "OK"}).is_success
    assert s.get(t).json()["status"] == "Ouvert"
    assert s.patch(t, json={"status": "Résolu"}).is_success
    assert a.post(t + "/rate", json={"rating": 4}).is_success
    assert s.patch(t, json={"status": "Fermé"}).is_success
    assert a.post(t + "/messages", json={"body": "OK"}).status_code == 422
    assert s.patch(t, json={"status": "Ouvert"}).is_success
    assert v.get("export").is_success
    stats = v.get("analytics/overview").json()
    assert (
        stats["ai"]["Modifiée"]
        and stats["categories"]
        and stats["response_sla"]
        and stats["resolution_sla"]
    )
    assert a.get("me").json()["notices"]
    assert a.patch("me", json={}).is_success


def test_articles():
    a, s = client("client"), client("agent")
    data = dict(
        subject="Procédure orange", body="INTRANET SECRET 123", visibility="Interne"
    )
    assert a.post("knowledge", json=data).status_code == 403
    i = s.post("knowledge", json=data).json()
    assert "INTRANET" not in a.get("knowledge?q=INTRANET").text
    assert a.get(f"knowledge/{i}").status_code == 403
    assert "INTRANET" not in a.post("chat", json={"body": "INTRANET SECRET"}).text
    assert s.patch(
        f"knowledge/{i}", json={**data, "body": "Nouvelle version", "archived": True}
    ).is_success
    assert len(s.get(f"knowledge/{i}").json()) == 1
    assert s.post("import", files={"file": ("ok.txt", b"FAQ")}).json() == "FAQ"
    assert a.post("import", files={"file": ("ok.txt", b"FAQ")}).status_code == 403
    assert a.post("chat", json={"body": "Comment retrouver ma facture ?"}).json()[
        "reply"
    ]
    assert not a.post("chat", json={"body": "Remboursement de ma facture"}).json()[
        "reply"
    ]
    assert not a.post("chat", json={"body": "Planète Neptune"}).json()["reply"]


def test_admin():
    a = client("admin")
    assert a.patch("admin/4", json={"role": "Client"}).status_code == 422
    assert a.patch("admin/8", json={"role": "Agent"}).is_success
    assert a.patch(
        "admin/1", json={"priority": "Normale", "reply": 100, "resolve": 200}
    ).is_success
    assert len(a.get("admin").json()["logs"]) >= 2


def test_outage(monkeypatch):
    def fail(*args):
        raise RuntimeError("Unavailable")

    monkeypatch.setattr(m.ia, "predict", fail)
    monkeypatch.setattr(m.ia, "draft", fail)
    a, s = client("client"), client("agent")
    i = a.post("tickets", json={"subject": "Panne", "body": "Test"}).json()
    assert s.post(f"tickets/{i}/suggest-reply").json()["state"] == "Erreur"
    assert s.post(f"tickets/{i}/messages", json={"body": "Bonjour"}).is_success


def test_reset(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("SMTP_HOST", raising=False)
    h = client("demo7")
    email = "demo7@support.test"
    assert h.post("auth/forgot", json=dict(email=email)).is_success
    data = dict(token=Path("data/reset.txt").read_text(), password="Different!123")
    assert h.post("auth/reset", json=data).is_success
    assert h.post("auth/reset", json=data).status_code == 422
    assert h.get("tickets").status_code == 401
    assert h.post(
        "auth/login", json=dict(email=email, password=data["password"])
    ).is_success


def test_guard(monkeypatch):
    assert m.ia.priority("Panne générale")[0] == "Critique"
    assert m.ia.priority("Merci pour tout")[0] == "Faible"
    assert m.ia.priority("question", 25)[0] == "Élevée"
    a = client("client")
    assert (
        a.post("tickets/36/files", files={"file": ("image.png", b"bad")}).status_code
        == 422
    )
    from io import BytesIO
    from pypdf import PdfWriter

    pdf = PdfWriter()
    pdf.add_blank_page(width=200, height=300)
    stream = BytesIO()
    pdf.write(stream)
    assert a.post(
        "tickets/36/files", files={"file": ("f.pdf", stream.getvalue())}
    ).is_success
    assert (
        a.post(
            "tickets/36/files", files={"file": ("f.pdf", b"%PDF-invalid")}
        ).status_code
        == 422
    )
