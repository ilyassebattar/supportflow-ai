from store import *
from fastapi import FastAPI, Depends, Request, Response, HTTPException, UploadFile
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import IntegrityError
from pydantic import BaseModel, Field, ConfigDict
from collections import Counter, defaultdict, deque
import secrets, hashlib, re, io, csv, math, urllib.parse, statistics, smtplib
from email.message import EmailMessage
from pypdf import PdfReader
from contextlib import asynccontextmanager


@asynccontextmanager
async def lifespan(app):
    init()
    yield


app = FastAPI(title="SupportFlow AI", version="1.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory="static"))


@app.get("/")
def home():
    return FileResponse("static/index.html")


def check(ok, msg="Accès refusé", code=403):
    if not ok:
        raise HTTPException(code, msg)


def invalid(ok, msg="Vérifiez les champs du formulaire."):
    check(ok, msg, 422)


@app.exception_handler(RequestValidationError)
async def bad(req, e):
    return JSONResponse({"detail": "Vérifiez les champs requis et leur longueur."}, 422)


@app.exception_handler(IntegrityError)
async def conflict(req, e):
    return JSONResponse({"detail": "Cette valeur existe déjà ou est invalide."}, 409)


@app.middleware("http")
async def security(req: Request, call_next):
    t = time.monotonic()
    if req.method not in ("GET", "HEAD") and req.headers.get("X-SupportFlow") != "1":
        return JSONResponse({"detail": "Requête non autorisée"}, 403)
    if int(req.headers.get("content-length", "0")) > 6_000_000:
        return JSONResponse({"detail": "Fichier trop volumineux"}, 413)
    try:
        res = await call_next(req)
    except Exception as e:
        logging.error(json.dumps(dict(event="error", type=type(e).__name__)))
        res = JSONResponse({"detail": "Service temporairement indisponible."}, 500)
    res.headers.update(
        {
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "no-store",
            "Referrer-Policy": "no-referrer",
            "X-Frame-Options": "DENY",
        }
    )
    if req.url.path == "/":
        res.headers["Content-Security-Policy"] = (
            "default-src 'self'; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'none'"
        )
    logging.getLogger("uvicorn.error").info(
        json.dumps(
            dict(
                route=getattr(req.scope.get("route"), "path", "static"),
                status=res.status_code,
                ms=round((time.monotonic() - t) * 1000),
            )
        )
    )
    return res


def conn():
    with db.begin() as c:
        yield c


C = Depends(conn)


def digest(x):
    return hashlib.sha256(x.encode()).hexdigest()


def user(req: Request, c=C):
    u = one(
        c,
        "SELECT u.id,u.name,u.email,u.role FROM users u JOIN sessions s ON s.uid=u.id WHERE token=:k AND expires>:t AND purpose='login'",
        k=digest(req.cookies.get("sf", "")),
        t=now(),
    )
    check(u, "Veuillez vous connecter.", 401)
    return u


U = Depends(user)


def staff(u):
    return u["role"] != "Client"


def lead(u):
    return u["role"] in roles[2:]


def admin(u):
    check(u["role"] == roles[3])


def get(c, u, i):
    t = one(c, "SELECT * FROM tickets WHERE id=:i", i=i)
    check(t and (staff(u) or t["customer"] == u["id"]), "Ticket introuvable", 404)
    return t


class Data(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    name: str = Field("", max_length=70)
    email: str = Field("", max_length=160)
    password: str = Field("", max_length=128)
    token: str = ""
    subject: str = Field("", max_length=150)
    body: str = Field("", max_length=12000)
    category: str = ""
    priority: str = ""
    status: str = ""
    agent: int | None = None
    internal: bool = False
    escalated: bool = False
    rating: int = 0
    visibility: str = ""
    archived: bool = False
    role: str = ""
    suggestion: int = 0
    feedback: str = ""
    customer: int = 0
    reply: int = 0
    resolve: int = 0


attempts = defaultdict(deque)


def limit(req):
    a = attempts[req.client.host]
    while a and a[0] < now() - 60:
        a.popleft()
    check(len(a) < 30, "Réessayez dans une minute.", 429)
    a.append(now())


def session(c, i, purpose, seconds):
    token = secrets.token_urlsafe(32)
    run(
        c,
        "DELETE FROM sessions WHERE expires<:t OR (uid=:i AND purpose=:p AND purpose='reset')",
        t=now(),
        i=i,
        p=purpose,
    )
    run(
        c,
        "INSERT INTO sessions VALUES(:k,:i,:t,:p)",
        k=digest(token),
        i=i,
        p=purpose,
        t=now() + seconds,
    )
    return token


@app.get("/api/config")
def config():
    return dict(demo=DEMO)


@app.post("/api/auth/{action}")
def auth(action: str, x: Data, req: Request, res: Response, c=C):
    if action == "logout":
        run(
            c,
            "DELETE FROM sessions WHERE token=:k",
            k=digest(req.cookies.get("sf", "")),
        )
        res.delete_cookie("sf")
        return True
    limit(req)
    mail = x.email.lower()
    u = one(c, "SELECT * FROM users WHERE email=:m", m=mail)
    if action == "forgot":
        if u:
            token = session(c, u["id"], "reset", 1200)
            if os.getenv("SMTP_HOST"):
                msg = EmailMessage()
                msg["To"], msg["From"], msg["Subject"] = (
                    mail,
                    os.environ["SMTP_FROM"],
                    "SupportFlow • Réinitialisation",
                )
                msg.set_content("Code valable 20 minutes : " + token)
                with smtplib.SMTP(os.environ["SMTP_HOST"], 587, timeout=8) as smtp:
                    smtp.starttls()
                    smtp.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])
                    smtp.send_message(msg)
            elif DEMO:
                Path("data").mkdir(exist_ok=True)
                Path("data/reset.txt").write_text(token)
        return True
    if action == "reset":
        row = one(
            c,
            "SELECT uid FROM sessions WHERE purpose='reset' AND expires>:t AND token=:k",
            t=now(),
            k=digest(x.token),
        )
        invalid(
            row and len(x.password) >= 10, "Code expiré ou mot de passe trop court."
        )
        run(
            c,
            "UPDATE users SET password=:v WHERE id=:i",
            v=pwd.hash(x.password),
            i=row["uid"],
        )
        run(c, "DELETE FROM sessions WHERE uid=:i", i=row["uid"])
        audit(c, row["uid"], "Réinitialisation", "Compte", row["uid"])
        return True
    if action == "register":
        invalid(
            re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", mail)
            and len(x.password) >= 10
            and x.name
        )
        i = add(
            c,
            "users",
            name=x.name,
            email=mail,
            password=pwd.hash(x.password),
            role="Client",
        )
        audit(c, i, "Inscription", "Compte", i)
    else:
        invalid(action == "login")
        try:
            valid = u and pwd.verify(u["password"], x.password)
        except Exception:
            valid = False
        check(valid, "Identifiants incorrects.", 401)
        i = u["id"]
    res.set_cookie(
        "sf",
        session(c, i, "login", 28800),
        max_age=28800,
        httponly=True,
        samesite="lax",
        secure=os.getenv("SECURE_COOKIE") == "1",
    )
    return True


@app.get("/api/me")
def me(c=C, u=U):
    return dict(
        user=u,
        people=(
            rows(c, "SELECT id,name,role FROM users ORDER BY name") if staff(u) else []
        ),
        states=states,
        categories=CATS,
        priorities=list(policies),
        notices=rows(
            c, "SELECT * FROM notices WHERE uid=:i ORDER BY id DESC LIMIT 30", i=u["id"]
        ),
    )


@app.patch("/api/me")
def edit_me(x: Data, c=C, u=U):
    if x.name:
        run(c, "UPDATE users SET name=:n WHERE id=:i", n=x.name, i=u["id"])
    else:
        run(c, "UPDATE notices SET seen=1 WHERE uid=:i", i=u["id"])
    return True


@app.get("/api/admin")
def settings(c=C, u=U):
    admin(u)
    return dict(
        users=rows(c, "SELECT id,name,email,role FROM users ORDER BY id"),
        sla=rows(c, "SELECT * FROM sla ORDER BY reply"),
        logs=rows(c, "SELECT * FROM audit ORDER BY id DESC LIMIT 150"),
    )


@app.patch("/api/admin/{i}")
def change(i: int, x: Data, c=C, u=U):
    admin(u)
    if x.role:
        invalid(
            i != u["id"]
            and x.role in roles
            and one(c, "SELECT id FROM users WHERE id=:i", i=i)
        )
        invalid(
            x.role != "Client"
            or not one(c, "SELECT id FROM tickets WHERE agent=:i LIMIT 1", i=i),
            "Réaffectez d’abord les tickets de cet agent.",
        )
        run(c, "UPDATE users SET role=:r WHERE id=:i", r=x.role, i=i)
        run(c, "DELETE FROM sessions WHERE uid=:i", i=i)
        audit(c, u["id"], "Rôle → " + x.role, "Compte", i)
    else:
        invalid(x.priority in policies and 0 < x.reply < x.resolve < 100000)
        run(
            c,
            "UPDATE sla SET reply=:a,resolve=:b WHERE priority=:p",
            a=x.reply,
            b=x.resolve,
            p=x.priority,
        )
        audit(c, u["id"], "Politique " + x.priority, "SLA", i)
    return True


def listing(c, u):
    return rows(
        c,
        """SELECT t.*,a.name AS owner,b.name AS assignee,r.rating FROM tickets t JOIN users a ON a.id=t.customer LEFT JOIN users b ON b.id=t.agent LEFT JOIN ratings r ON r.ticket=t.id WHERE (:staff=1 OR t.customer=:i) ORDER BY t.updated DESC,t.id DESC""",
        staff=int(staff(u)),
        i=u["id"],
    )


@app.get("/api/tickets")
def tickets(c=C, u=U):
    return listing(c, u)


@app.post("/api/tickets")
def new(x: Data, c=C, u=U):
    invalid(x.subject and x.body and (not x.category or x.category in CATS))
    uid = x.customer if staff(u) else u["id"]
    invalid(
        one(c, "SELECT id FROM users WHERE id=:i AND role='Client'", i=uid),
        "Choisissez un client.",
    )
    return create(c, uid, x.subject, x.body, x.category)


@app.get("/api/tickets/{i}")
def detail(i: int, c=C, u=U):
    t = get(c, u, i)
    if staff(u):
        pred = one(c, "SELECT * FROM predictions WHERE ticket=:i", i=i)
        pred["priority"], pred["reason"] = ia.priority(
            t["subject"] + " " + t["description"],
            (now() - t["created"]) / 3600 if not t["resolved"] else 0,
        )
        pred["signal"] = (
            "Frustration possible, vérifier le contexte"
            if re.search(
                "inadmissible|exaspere|inacceptable|ras le bol|scandale|furieux|mecontent",
                ia.norm(t["description"]),
            )
            else ""
        )
        t["prediction"] = pred
    t["messages"] = rows(
        c,
        "SELECT m.*,a.name,a.role FROM messages m JOIN users a ON a.id=m.author WHERE ticket=:i AND (internal=0 OR :s=1) ORDER BY m.id",
        i=i,
        s=int(staff(u)),
    )
    t["files"] = rows(c, "SELECT id,name FROM files WHERE ticket=:i", i=i)
    t["rating"] = one(c, "SELECT rating,comment FROM ratings WHERE ticket=:i", i=i)
    return t


def notify(c, t, uid, body):
    if uid:
        add(c, "notices", uid=uid, ticket=t["id"], body=body, created=now())


def event_msg(c, i, u, body, internal=0, kind="event"):
    add(
        c,
        "messages",
        ticket=i,
        author=u["id"],
        body=body,
        internal=internal,
        kind=kind,
        created=now(),
    )


@app.patch("/api/tickets/{i}")
def update(i: int, x: Data, c=C, u=U):
    t = get(c, u, i)
    check(staff(u))
    edits = {}
    for key, options in [
        ("status", states),
        ("priority", policies),
        ("category", CATS),
    ]:
        v = getattr(x, key)
        if v and v != t[key]:
            invalid(v in options)
            edits[key] = v
    if "agent" in x.model_fields_set and x.agent != t["agent"]:
        check(
            lead(u) or (x.agent == u["id"] and not t["agent"]),
            "Réaffectation réservée à la supervision.",
        )
        invalid(
            not x.agent
            or one(c, "SELECT id FROM users WHERE id=:i AND role!='Client'", i=x.agent)
        )
        edits["agent"] = x.agent or None
        notify(c, t, x.agent, "Ticket attribué")
    if "escalated" in x.model_fields_set and x.escalated != bool(t["escalated"]):
        check(x.escalated or lead(u))
        edits["escalated"] = int(x.escalated)
        if x.escalated:
            for r in rows(c, "SELECT id FROM users WHERE role='Superviseur'"):
                notify(c, t, r["id"], "Escalade à examiner")
    if "status" in edits:
        invalid(
            x.status
            in {
                "Nouveau": ["Ouvert"],
                "Ouvert": ["En attente", "Résolu"],
                "En attente": ["Ouvert", "Résolu"],
                "Résolu": ["Fermé", "Ouvert"],
                "Fermé": ["Ouvert"],
            }[t["status"]],
            "Transition de statut non autorisée.",
        )
        invalid(
            x.status != "En attente" or x.body,
            "Indiquez ce que vous attendez du client.",
        )
        edits["resolved"] = (t["resolved"] or now()) if x.status in states[3:] else None
        event_msg(
            c, i, u, x.status + (" · " + x.body if x.status == "En attente" else "")
        )
        notify(c, t, t["customer"], x.status)
    if "priority" in edits:
        edits.update(dates(c, x.priority, t["created"]))
    if edits:
        info = " · ".join(
            f'{k} → {v or "—"}'
            for k, v in [
                ("Catégorie", edits.get("category")),
                ("Priorité", edits.get("priority")),
                ("Agent", edits.get("agent", "skip") if "agent" in edits else "skip"),
                (
                    "Escalade",
                    (
                        ("oui" if x.escalated else "non")
                        if "escalated" in edits
                        else "skip"
                    ),
                ),
            ]
            if v != "skip" and (v is not None or k == "Agent")
        )
        if info:
            event_msg(c, i, u, info, 1)
        run(
            c,
            "UPDATE tickets SET updated=:t,"
            + ",".join(f"{k}=:{k}" for k in edits)
            + " WHERE id=:i",
            t=now(),
            i=i,
            **edits,
        )
        audit(
            c,
            u["id"],
            " · ".join(filter(None, [info, edits.get("status")])),
            "Ticket",
            i,
        )
    return True


def feedback(c, u, i, x, body=""):
    check(staff(u))
    r = one(
        c,
        "SELECT * FROM ai WHERE id=:s AND actor=:a AND ticket=:i",
        s=x.suggestion,
        a=u["id"],
        i=i,
    )
    invalid(r and r["reply"])
    f = ("Acceptée" if body == r["reply"] else "Modifiée") if body else x.feedback
    invalid(f in ["Acceptée", "Modifiée", "Rejetée"])
    run(
        c,
        "UPDATE ai SET feedback=:f,validated=:b WHERE id=:s",
        f=f,
        b=body,
        s=x.suggestion,
    )


@app.post("/api/tickets/{i}/messages")
def message(i: int, x: Data, c=C, u=U):
    t = get(c, u, i)
    check(not x.internal or staff(u))
    invalid(x.body and t["status"] != "Fermé", "Ticket fermé ou message vide.")
    if x.suggestion and not x.internal:
        feedback(c, u, i, x, x.body)
    event_msg(c, i, u, x.body, int(x.internal), "message")
    if not x.internal:
        if staff(u) and t["status"] == "Nouveau":
            notify(c, t, t["customer"], "Ouvert")
        if staff(u):
            run(
                c,
                "UPDATE tickets SET first_reply=COALESCE(first_reply,:t) WHERE id=:i",
                i=i,
                t=now(),
            )
        if (staff(u) and t["status"] == "Nouveau") or (
            not staff(u) and t["status"] in states[2:4]
        ):
            run(c, "UPDATE tickets SET status='Ouvert',resolved=NULL WHERE id=:i", i=i)
            event_msg(c, i, u, "Ouvert")
        notify(c, t, t["customer"] if staff(u) else t["agent"], "Nouveau message")
    run(c, "UPDATE tickets SET updated=:t WHERE id=:i", t=now(), i=i)
    return True


@app.post("/api/tickets/{i}/rate")
def rate(i: int, x: Data, c=C, u=U):
    t = get(c, u, i)
    check(t["customer"] == u["id"] and t["resolved"])
    invalid(1 <= x.rating <= 5)
    run(
        c, "INSERT INTO ratings VALUES(:i,:r,:b,:t)", i=i, r=x.rating, b=x.body, t=now()
    )
    return True


def upload(file, docs=False):
    data = file.file.read(5_000_001)
    invalid(0 < len(data) <= 5_000_000, "Limite de 5 Mo par fichier.")
    types = {
        "pdf": ("application/pdf", b"%PDF-"),
        "png": ("image/png", b"\x89PNG\r\n\x1a\n"),
        "jpg": ("image/jpeg", b"\xff\xd8\xff"),
        "txt": ("text/plain", b""),
    }
    name = Path(file.filename or "").name[:140]
    ext = name.split(".")[-1].lower()
    if ext == "jpeg":
        ext = "jpg"
    invalid(
        ext in types
        and data.startswith(types[ext][1])
        and (not docs or ext in ("pdf", "txt")),
        "Format invalide.",
    )
    try:
        if ext == "txt":
            invalid(b"\0" not in data)
            data.decode()
        if ext == "pdf":
            pdf = PdfReader(io.BytesIO(data))
            invalid(not pdf.is_encrypted and len(pdf.pages) <= 80)
        if docs:
            body = (
                data.decode()
                if ext == "txt"
                else "\n".join(page.extract_text() or "" for page in pdf.pages)
            )
            invalid(0 < len(body.strip()) <= 12000)
            return body
    except Exception:
        raise HTTPException(
            422,
            "Fichier illisible, protégé ou trop long (12 000 caractères à l’import).",
        )
    return name, types[ext][0], data


@app.post("/api/tickets/{i}/files")
def attach(i: int, file: UploadFile, c=C, u=U):
    get(c, u, i)
    name, mime, data = upload(file)
    return add(c, "files", ticket=i, author=u["id"], name=name, mime=mime, content=data)


@app.get("/api/files/{i}")
def download(i: int, c=C, u=U):
    f = one(c, "SELECT * FROM files WHERE id=:i", i=i)
    check(f, "Fichier introuvable", 404)
    get(c, u, f["ticket"])
    return Response(
        bytes(f["content"]),
        media_type=f["mime"],
        headers={
            "Content-Disposition": "attachment; filename*=UTF-8''"
            + urllib.parse.quote(f["name"])
        },
    )


@app.post("/api/import")
def extract(file: UploadFile, u=U):
    check(staff(u))
    return upload(file, True)


@app.get("/api/knowledge")
def knowledge(q: str = "", c=C, u=U):
    items = rows(
        c,
        "SELECT * FROM articles"
        + ("" if staff(u) else " WHERE visibility='Public' AND archived=0")
        + " ORDER BY updated DESC,id",
    )
    if not q.strip():
        return items
    scores = {
        r["id"]: r["score"]
        for r in reversed(ia.rank(q[:300], sources(c, not staff(u))))
    }

    def score(a):
        return max(
            scores.get(a["id"], 0),
            int(ia.norm(q) in ia.norm(a["title"] + " " + a["body"])),
        )

    return sorted([a for a in items if score(a) > 0.21], key=score, reverse=True)


@app.get("/api/knowledge/{i}")
def history(i: int, c=C, u=U):
    check(staff(u))
    return rows(c, "SELECT * FROM versions WHERE article=:i ORDER BY version DESC", i=i)


@app.post("/api/knowledge")
@app.patch("/api/knowledge/{i}")
def article(x: Data, i: int = 0, c=C, u=U):
    check(staff(u))
    invalid(x.subject and x.body and x.visibility in ("Public", "Interne"))
    fields = dict(
        title=x.subject,
        body=x.body,
        visibility=x.visibility,
        updated=now(),
        archived=int(x.archived),
    )
    if i:
        a = one(c, "SELECT * FROM articles WHERE id=:i", i=i)
        invalid(a)
        a.pop("archived")
        add(c, "versions", article=a.pop("id"), **a)
        run(
            c,
            "UPDATE articles SET title=:title,body=:body,visibility=:visibility,version=version+1,archived=:archived,updated=:updated WHERE id=:i",
            i=i,
            **fields,
        )
    else:
        i = add(c, "articles", version=1, **fields)
    index(c, i, x.subject, x.body)
    audit(
        c,
        u["id"],
        "Archivage" if x.archived else "Publication " + x.visibility,
        "Article",
        i,
    )
    return i


def suggest(c, u, q, i=None):
    start = time.perf_counter()
    mode = "extractif-v1"
    try:
        reply, refs = ia.draft(q, sources(c, not i), not i)
        if i and reply:
            generated = ia.local_rewrite(refs[0]["passage"])
            if generated:
                reply, mode = generated, os.environ["OLLAMA_MODEL"]
        state = "" if reply else "Abstention"
    except Exception:
        reply, refs, state = "", [], "Erreur"
    ms = round((time.perf_counter() - start) * 1000)
    key = add(
        c,
        "ai",
        actor=u["id"],
        ticket=i,
        reply=reply,
        model=ia.VERSION + " / " + mode,
        elapsed=ms,
        feedback=state,
        sources=json.dumps(refs),
        created=now(),
    )
    return dict(id=key, reply=reply, sources=refs, ms=ms, state=state)


@app.post("/api/chat")
def chat(x: Data, c=C, u=U):
    invalid(x.body)
    return suggest(c, u, x.body)


@app.post("/api/tickets/{i}/suggest-reply")
def assist(i: int, c=C, u=U):
    check(staff(u))
    t = get(c, u, i)
    last = one(
        c,
        "SELECT body FROM messages WHERE ticket=:i AND author=:a AND internal=0 ORDER BY id DESC LIMIT 1",
        i=i,
        a=t["customer"],
    )
    return suggest(
        c,
        u,
        t["subject"] + " " + t["description"] + (" " + last["body"] if last else ""),
        i,
    )


@app.post("/api/tickets/{i}/feedback")
def review(i: int, x: Data, c=C, u=U):
    feedback(c, u, i, x)
    return True


def overview(c, u):
    check(staff(u))
    ts = listing(c, u)

    def avg(k):
        times = [(t[k] - t["created"]) / 60 for t in ts if t[k]]
        return round(statistics.mean(times), 1) if times else None

    def sla(k, d):
        return Counter(
            (
                "Dépassé"
                if (t[k] or now()) > t[d]
                else ("Respecté" if t[k] else "En cours")
            )
            for t in ts
        )

    logs = rows(c, "SELECT elapsed,feedback,ticket FROM ai")
    ratings = [t["rating"] for t in ts if t["rating"]]
    return dict(
        total=len(ts),
        categories=Counter(t["category"] for t in ts),
        statuses=Counter(t["status"] for t in ts),
        days={
            time.strftime("%d/%m", time.gmtime(now() - 86400 * j)): sum(
                t["created"] // 86400 == now() // 86400 - j for t in ts
            )
            for j in reversed(range(7))
        },
        workload=Counter(
            t["assignee"] or "Non attribué" for t in ts if not t["resolved"]
        ),
        reply=avg("first_reply"),
        resolve=avg("resolved"),
        response_sla=sla("first_reply", "reply_due"),
        resolution_sla=sla("resolved", "due"),
        rating=round(statistics.mean(ratings), 1) if ratings else None,
        ai=Counter(
            a["feedback"] or ("À valider" if a["ticket"] else "FAQ") for a in logs
        ),
        calls=len(logs),
        p90=(
            sorted(a["elapsed"] for a in logs)[math.ceil(0.9 * len(logs)) - 1]
            if logs
            else None
        ),
        model=ia.VERSION,
    )


@app.get("/api/analytics/overview")
def analytics(c=C, u=U):
    return overview(c, u)


@app.get("/api/export")
def export(c=C, u=U):
    check(lead(u))
    f = io.StringIO()
    w = csv.writer(f, delimiter=";")
    w.writerow(["Indicateur", "Groupe", "Valeur"])
    for k, v in overview(c, u).items():
        for label, n in (v if isinstance(v, dict) else {"": v}).items():
            w.writerow(
                [k, "'" + label if label.startswith(("=", "+", "-", "@")) else label, n]
            )
    audit(c, u["id"], "Export CSV", "Rapport", 0)
    return Response(
        "\ufeff" + f.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=supportflow.csv"},
    )


@app.get("/api/health")
def health(c=C):
    run(c, "SELECT 1")
    return {"status": "ok", "encoder": ia.VERSION}
