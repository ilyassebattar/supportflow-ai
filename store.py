import os, json, time, logging
from pathlib import Path
from sqlalchemy import create_engine, text, event
from argon2 import PasswordHasher
import intelligence as ia
from corpus import CATS, FAQ

URL = os.getenv("DATABASE_URL", "sqlite:///support.db")
PG = URL.startswith("postgres")
db = create_engine(
    URL,
    connect_args={} if PG else {"check_same_thread": False, "timeout": 15},
    pool_pre_ping=True,
)
if not PG:

    @event.listens_for(db, "connect")
    def enable(c, _):
        c.execute("PRAGMA foreign_keys=ON")
        c.execute("PRAGMA journal_mode=WAL")


DEMO = os.getenv("DEMO", "1") == "1"
pwd = PasswordHasher()
now = lambda: int(time.time())
roles = ["Client", "Agent", "Superviseur", "Administrateur"]
states = ["Nouveau", "Ouvert", "En attente", "Résolu", "Fermé"]
policies = {
    "Faible": (480, 4320),
    "Normale": (240, 1440),
    "Élevée": (60, 480),
    "Critique": (15, 120),
}


def run(c, q, **args):
    return c.execute(text(q), args)


def rows(c, q, **args):
    return [dict(r) for r in run(c, q, **args).mappings()]


def one(c, q, **args):
    return next(iter(rows(c, q, **args)), None)


def add(c, table, **kw):
    # Column names are exclusively specified by server code.
    return run(
        c,
        "INSERT INTO "
        + table
        + " ("
        + ",".join(kw)
        + ") VALUES ("
        + ",".join(":" + k for k in kw)
        + ") RETURNING id",
        **kw,
    ).scalar_one()


def audit(c, actor, action, entity, target):
    add(
        c,
        "audit",
        actor=actor,
        action=action,
        entity=entity,
        target=target,
        created=now(),
    )


def index(c, i, title, body):
    run(c, "DELETE FROM chunks WHERE article=:i", i=i)
    for p in ia.passages(body):
        v = json.dumps(ia.embed(title + " " + p).tolist())
        run(
            c,
            "INSERT INTO chunks(article,passage,encoder,embedding) VALUES(:i,:p,:e,"
            + ("CAST(:v AS vector)" if PG else ":v")
            + ")",
            i=i,
            p=p,
            e=ia.VERSION,
            v=v,
        )


def sources(c, public):
    return rows(
        c,
        "SELECT a.id,a.title,a.version,a.visibility,k.passage,k.embedding,k.encoder FROM articles a JOIN chunks k ON k.article=a.id WHERE a.archived=0"
        + (" AND a.visibility='Public'" if public else ""),
    )


def dates(c, p, t):
    s = one(c, "SELECT * FROM sla WHERE priority=:p", p=p)
    return dict(reply_due=t + s["reply"] * 60, due=t + s["resolve"] * 60)


def create(c, uid, subject, body, cat="", t=None, **kw):
    t = t or now()
    try:
        label, score = ia.predict(subject + " " + body)
        p, r = ia.priority(subject + " " + body)
    except Exception:
        label, score, p, r = "Autre", 0, "Normale", "Analyse indisponible"
        logging.warning('{"event":"prediction_failed"}')
    i = add(
        c,
        "tickets",
        customer=uid,
        subject=subject,
        description=body,
        category=cat or label,
        priority=p,
        created=t,
        updated=t,
        status=kw.pop("status", "Nouveau"),
        **dates(c, p, t),
        **kw,
    )
    add(
        c,
        "predictions",
        ticket=i,
        category=label,
        confidence=score,
        priority=p,
        reason=r,
        model="TF-IDF LR v1 / règles v1",
        created=t,
    )
    audit(c, uid, "Création", "Ticket", i)
    return i


def init():
    with db.begin() as c:
        schema = Path("schema.sql").read_text("utf8")
        if PG:
            run(c, "CREATE EXTENSION IF NOT EXISTS vector")
            schema = (
                schema.replace("id INTEGER PRIMARY KEY", "id SERIAL PRIMARY KEY")
                .replace(" BLOB", " BYTEA")
                .replace("embedding TEXT", "embedding vector(384)")
            )
        for q in schema.split(";"):
            if q.strip():
                run(c, q)
        if PG:
            run(
                c,
                "CREATE INDEX IF NOT EXISTS vectors_idx ON chunks USING hnsw (embedding vector_cosine_ops)",
            )
        if one(c, "SELECT id FROM users LIMIT 1"):
            return
        for p, (a, b) in policies.items():
            run(c, "INSERT INTO sla VALUES(:p,:a,:b)", p=p, a=a, b=b)
        if not DEMO:
            if len(os.getenv("ADMIN_PASSWORD", "")) < 14:
                raise RuntimeError("ADMIN_PASSWORD requis (14 caractères)")
            add(
                c,
                "users",
                name="Admin",
                role=roles[3],
                email=os.environ["ADMIN_EMAIL"].lower(),
                password=pwd.hash(os.environ["ADMIN_PASSWORD"]),
            )
            return
        for j, (title, body) in enumerate(FAQ):
            i = add(
                c,
                "articles",
                title=title,
                body=body,
                version=1,
                visibility="Public" if j < len(FAQ) - 1 else "Interne",
                updated=now(),
            )
            index(c, i, title, body)
        names = [
            "Lina Amrani",
            "Yanis Bennani",
            "Salma Idrissi",
            "Ilyass Battar",
            "Nora Alaoui",
            "Mehdi Tazi",
            "Adam Karim",
            "Inès Leroy",
            "Omar El Fassi",
            "Sarah Cohen",
            "Hugo Martin",
            "Nadia Saïdi",
        ]
        for j, n in enumerate(names):
            add(
                c,
                "users",
                name=n,
                role=roles[j] if j < 4 else ("Agent" if j < 6 else "Client"),
                email=(
                    ["client", "agent", "super", "admin"][j]
                    if j < 4
                    else "demo" + str(j)
                )
                + "@support.test",
                password=pwd.hash("SupportFlow!26"),
            )
        examples = [
            (
                "Impossible de réinitialiser mon mot de passe",
                3,
                "Le lien reçu par e-mail a expiré. Comment en obtenir un nouveau ?",
            ),
            (
                "Double prélèvement sur ma carte",
                1,
                "Le montant de ma commande apparaît deux fois sur mon relevé. Pouvez-vous vérifier ?",
            ),
            (
                "Suivi de commande indisponible",
                2,
                "Le colis a été expédié hier mais le lien de suivi reste vide.",
            ),
            (
                "Erreur 500 sur le tableau de bord",
                0,
                "Une erreur 500 se produit à chaque chargement de la page.",
            ),
            (
                "Demande de facture PDF",
                1,
                "Où puis-je télécharger ma facture du mois dernier ?",
            ),
            (
                "Modification de mon adresse e-mail",
                3,
                "Je souhaite changer mon adresse e-mail de connexion.",
            ),
            (
                "Panne générale de l’application",
                0,
                "Le service est indisponible pour tous les utilisateurs depuis ce matin.",
            ),
            (
                "Renseignements sur vos horaires",
                4,
                "Votre service est-il ouvert le week-end ?",
            ),
            (
                "Retard de livraison du colis",
                2,
                "La livraison était prévue hier. Où trouver le suivi ?",
            ),
            (
                "Export CSV bloqué",
                0,
                "Mon navigateur ne télécharge pas le fichier CSV.",
            ),
            (
                "Code de vérification non reçu",
                3,
                "Le code de connexion ne parvient pas à mon adresse e-mail.",
            ),
            (
                "Paiement refusé par carte",
                1,
                "Le paiement est rejeté malgré plusieurs tentatives.",
            ),
        ]
        for k in reversed(range(36)):
            subject, cat, body = examples[k % 12]
            t = now() - 60 * (
                [4, 13, 26, 47, 65, 95, 147, 210, 315, 460, 670, 900][k % 12]
                + (k // 12) * 1440
                + (max(0, k - 22) // 3) * 1440
            )
            st = (
                [0, 1, 2, 1, 0, 3, 1, 4, 2, 1, 0, 1][k]
                if k < 12
                else (k % 3 + 2 if k % 4 else 1)
            )
            agent = [2, 5, 6, 2, 5][k % 5] if st else None
            i = create(
                c,
                [1, 7, 8, 9, 10, 11, 12][k % 7],
                subject + ["", " · Boutique", " · Espace Pro"][k // 12],
                body,
                CATS[cat],
                t,
                status=states[st],
                agent=agent,
                first_reply=t + 420 if st else None,
                resolved=t + 3600 if st >= 3 else None,
            )
            if st:
                add(
                    c,
                    "messages",
                    ticket=i,
                    author=agent,
                    body=(
                        "Pouvez-vous préciser la référence concernée ?"
                        if st == 2
                        else (
                            "Votre demande a été traitée. Pouvez-vous confirmer que tout fonctionne ?"
                            if st >= 3
                            else "Bonjour, je vérifie votre dossier et je reviens vers vous."
                        )
                    ),
                    internal=0,
                    kind="message",
                    created=t + 420,
                )
            if st >= 3 and k % 2:
                run(
                    c,
                    "INSERT INTO ratings VALUES(:i,:r,'',:t)",
                    i=i,
                    r=4 + k % 2,
                    t=t + 3601,
                )
