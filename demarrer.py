"""Lanceur Windows et Linux, sans dépendance externe au premier appel."""

from pathlib import Path
import os, sys, venv, subprocess, time, urllib.request, json, webbrowser

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
url = "http://127.0.0.1:8765"


def alive():
    try:
        with urllib.request.urlopen(url + "/api/health", timeout=1) as r:
            return "encoder" in json.load(r)
    except Exception:
        return False


def start():
    if alive():
        print("SupportFlow est déjà en ligne.", url)
        if "--check" not in sys.argv:
            webbrowser.open(url)
        return
    exe = Path("Scripts/python.exe" if os.name == "nt" else "bin/python")
    py = ROOT / ".venv" / exe
    if not py.exists():
        print("Installation des dépendances dans .venv…")
        venv.create(".venv", with_pip=True)
    if not Path(".venv/installed").exists():
        subprocess.check_call(
            [str(py), "-m", "pip", "install", "-r", "requirements.txt"]
        )
        Path(".venv/installed").touch()
    Path("data").mkdir(exist_ok=True)
    env = dict(
        os.environ, DATABASE_URL="sqlite:///data/demo.db", DEMO="1", SECURE_COOKIE="0"
    )
    server = subprocess.Popen(
        [
            str(py),
            "-m",
            "uvicorn",
            "main:app",
            "--host",
            "127.0.0.1",
            "--port",
            "8765",
            "--no-access-log",
        ],
        env=env,
    )
    try:
        while server.poll() is None and not alive():
            time.sleep(0.5)
        if server.poll() is not None:
            raise RuntimeError("Impossible de démarrer le serveur.")
        print("SupportFlow AI", url, " • Ctrl+C pour arrêter")
        if "--check" in sys.argv:
            return
        webbrowser.open(url)
        server.wait()
    except KeyboardInterrupt:
        pass
    finally:
        if server.poll() is None:
            server.terminate()


if __name__ == "__main__":
    start()
