"""Copie cohérente de SQLite. Refuse d'écraser un fichier."""

import sqlite3, sys
from pathlib import Path


def clone(source, target):
    a, b = Path(source), Path(target)
    if not a.is_file() or b.exists():
        raise ValueError("Source absente ou destination existante")
    with (
        sqlite3.connect(a.resolve().as_uri() + "?mode=ro", uri=True) as src,
        sqlite3.connect(b) as dst,
    ):
        src.backup(dst)
        assert dst.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        assert not dst.execute("PRAGMA foreign_key_check").fetchall()
        print(
            b,
            dst.execute("SELECT COUNT(*) FROM tickets").fetchone()[0],
            "tickets, intégrité OK",
        )
    src.close()
    dst.close()


if __name__ == "__main__":
    clone(*sys.argv[1:])
