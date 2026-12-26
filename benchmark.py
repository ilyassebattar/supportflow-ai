"""Temps de réponse de l'API HTTP locale sur une base temporaire."""

from pathlib import Path
import tempfile, os, time, subprocess, sys
import httpx
import numpy as np


def measure():
    with tempfile.TemporaryDirectory() as d:
        import threading, uvicorn

        os.environ.update(
            DATABASE_URL="sqlite:///" + (Path(d) / "bench.db").as_posix(),
            DEMO="1",
            SECURE_COOKIE="0",
            OLLAMA_MODEL="",
        )
        from main import db, app

        server = uvicorn.Server(
            uvicorn.Config(app, host="127.0.0.1", port=18766, log_level="warning")
        )
        proc = threading.Thread(target=server.run)
        proc.start()
        try:
            with httpx.Client(
                base_url="http://127.0.0.1:18766/api/",
                headers={"X-SupportFlow": "1"},
                timeout=15,
            ) as h:
                for _ in range(100):
                    if not proc.is_alive():
                        raise RuntimeError("Le serveur de test a quitté.")
                    try:
                        if h.get("health").is_success:
                            break
                    except httpx.TransportError:
                        time.sleep(0.5)
                h.post(
                    "auth/login",
                    json=dict(email="agent@support.test", password="SupportFlow!26"),
                ).raise_for_status()
                assert len(h.get("tickets").json()) == 36
                sample = []
                for i in range(30):
                    start = time.perf_counter()
                    reply = (
                        h.post(f"tickets/{36-(i%12)}/suggest-reply")
                        .raise_for_status()
                        .json()
                    )
                    ms = (time.perf_counter() - start) * 1000
                    assert reply["state"] != "Erreur"
                    sample.append(ms)
                print(
                    "30 appels HTTP séquentiels sur 36 tickets, 11 articles, 1 session, P90 (ms)",
                    round(float(np.percentile(sample, 90)), 2),
                )
        finally:
            server.should_exit = True
            proc.join()
            db.dispose()


if __name__ == "__main__":
    measure()
