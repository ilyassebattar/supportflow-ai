import React, { useState as state, useEffect as effect, useRef } from "react";
import { createRoot } from "react-dom/client";
import {
  Ticket,
  LayoutDashboard,
  BookOpen,
  Settings2,
  Plus,
  Search,
  ChevronLeft,
  ChevronRight,
  ChevronDown,
  Bell,
  Sparkles,
  Inbox,
  Menu,
  X,
  SlidersHorizontal,
  Clock3,
  AlertTriangle,
  CheckCircle2,
  Paperclip,
  Send,
  LogOut,
  LockKeyhole,
  ArrowUpRight,
  ArrowLeft,
  RefreshCw,
  Download,
  History,
  Users,
  MessageCircle,
  ShieldCheck,
  UserRound,
  ArrowDownUp,
  FileText,
  PanelLeft,
  ArrowRight,
  Check,
  Bot,
  CalendarDays,
  LifeBuoy,
  Headphones,
  Star,
  Archive,
  PenLine,
  Activity,
  Eye,
  EyeOff,
  Mail,
} from "lucide-react";
import "@fontsource-variable/inter/index.css";
import "./style.css";
let announce = (s: string) => {};
async function api(path: string, data?: any, method = data ? "POST" : "GET") {
  const isFile = data instanceof FormData;
  const res = await fetch("/api/" + path, {
    method,
    headers: {
      "X-SupportFlow": "1",
      ...(!isFile ? { "Content-Type": "application/json" } : {}),
    },
    body: isFile ? data : JSON.stringify(data),
  });
  const value = await res.json();
  if (!res.ok) {
    if (res.status === 401 && !path.startsWith("auth") && path != "me")
      location.reload();
    throw Error(value.detail);
  }
  return value;
}
window.onunhandledrejection = (e) => {
  announce(e.reason?.message || "Opération interrompue.");
  e.preventDefault();
};
const roles = ["Client", "Agent", "Superviseur", "Administrateur"],
  emails = ["client", "agent", "super", "admin"];
const time = () => Date.now() / 1000,
  stamp = (t: number) =>
    new Date(t * 1000).toLocaleString("fr-FR", {
      day: "numeric",
      month: "short",
      hour: "2-digit",
      minute: "2-digit",
    });
const date = (t: number) => new Date(t * 1000).toLocaleDateString("sv-SE");
const duration = (s: number) =>
  s < 60
    ? "1 min"
    : s < 3600
      ? Math.floor(s / 60) + " min"
      : s < 86400
        ? Math.floor(s / 3600) +
          " h " +
          String(Math.floor((s % 3600) / 60)).padStart(2, "0")
        : Math.floor(s / 86400) + " j";
const norm = (s: string) =>
  s
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase();
const late = (t: any) =>
  !t.resolved && time() > (t.first_reply ? t.due : t.reply_due);
const id = (n: number) => "#" + String(n).padStart(4, "0");
const values = (e: any) => {
  e.preventDefault();
  return Object.fromEntries(new FormData(e.currentTarget));
};
function Brand() {
  return (
    <div className="brand">
      <img src="/static/logo.svg" width="34" alt="" />
      SupportFlow <b>AI</b>
    </div>
  );
}
function Avatar({ name }: { name: string }) {
  return (
    <span className={"av a" + (name.charCodeAt(0) % 6)}>
      {name
        .split(" ")
        .map((x) => x[0])
        .slice(0, 2)
        .join("")
        .toUpperCase()}
    </span>
  );
}
function Modal({ title, close, children }: any) {
  const ref = useRef<HTMLDialogElement>(null);
  effect(() => {
    ref.current?.showModal();
  }, []);
  return (
    <dialog ref={ref} onCancel={close}>
      <div className="row">
        <h2>{title}</h2>
        <button aria-label="Fermer" className="icon" onClick={close}>
          <X />
        </button>
      </div>
      {children}
    </dialog>
  );
}
function Login({ load, demo }: any) {
  const [mode, M] = state("login"),
    [show, S] = state(false),
    [busy, B] = state(false);
  const title = {
    login: "Connexion",
    register: "Créer un compte",
    forgot: "Mot de passe oublié",
    reset: "Nouveau mot de passe",
  }[mode];
  async function go(data: any, action = mode) {
    B(true);
    try {
      await api("auth/" + action, data);
      if (action == "forgot") {
        M("reset");
        return;
      }
      if (action == "reset") {
        M("login");
        announce("Mot de passe modifié");
        return;
      }
      await load();
    } finally {
      B(false);
    }
  }
  return (
    <main className="login">
      <section>
        <Brand />
        <h1>{title}</h1>
        <p>
          {mode == "login"
            ? "Accédez à votre espace de support."
            : mode == "reset"
              ? demo
                ? "Le code local est dans data/reset.txt."
                : "Saisissez le code reçu par e-mail."
              : "Utilisez votre adresse e-mail."}
        </p>
        <form key={mode} onSubmit={(e) => go(values(e))}>
          {mode == "register" && (
            <label>
              Nom complet
              <input required name="name" />
            </label>
          )}
          {mode != "reset" ? (
            <label>
              Adresse e-mail
              <input
                type="email"
                placeholder="nom@entreprise.fr"
                name="email"
                required
              />
            </label>
          ) : (
            <label>
              Code
              <input name="token" required />
            </label>
          )}
          {mode != "forgot" && (
            <label>
              Mot de passe
              <div className="password">
                <input
                  type={show ? "text" : "password"}
                  name="password"
                  placeholder="10 caractères minimum"
                  minLength={mode == "login" ? 1 : 10}
                  required
                />
                <button
                  type="button"
                  className="icon"
                  aria-label="Afficher ou masquer"
                  onClick={() => S(!show)}
                >
                  {show ? <EyeOff /> : <Eye />}
                </button>
              </div>
            </label>
          )}
          {mode == "login" && (
            <button className="link" type="button" onClick={() => M("forgot")}>
              Mot de passe oublié ?
            </button>
          )}
          <button className="primary" disabled={busy}>
            {mode == "login"
              ? "Se connecter"
              : mode == "forgot"
                ? "Recevoir un code"
                : title}
            <ArrowRight />
          </button>
        </form>
        <button
          className="link"
          onClick={() => M(mode == "login" ? "register" : "login")}
        >
          {mode == "login" ? "Créer un compte client" : "Retour à la connexion"}
        </button>
        {demo && mode == "login" && (
          <>
            <hr />
            <h3>Accès démo</h3>
            <div className="demos">
              {roles.map((r, j) => {
                const Icon = [UserRound, Headphones, Users, ShieldCheck][j];
                return (
                  <button
                    key={r}
                    disabled={busy}
                    onClick={() =>
                      go({
                        email: emails[j] + "@support.test",
                        password: "SupportFlow!26",
                      })
                    }
                  >
                    <Icon />
                    {r}
                  </button>
                );
              })}
            </div>
          </>
        )}
      </section>
    </main>
  );
}
function Status({ s }: any) {
  return <span className={"badge " + norm(s).split(" ")[0]}>{s}</span>;
}
function Priority({ p }: any) {
  return (
    <span className={"priority " + norm(p)}>
      <i>
        <b />
        <b />
        <b />
      </i>
      {p}
    </span>
  );
}
function Kpis({ list, pick }: any) {
  const sets = [
    list,
    list.filter((t) => ["Nouveau", "Ouvert"].includes(t.status)),
    list.filter((t) => t.status == "En attente"),
    list.filter(late),
  ];
  return (
    <div className="kpis">
      {["Total des tickets", "À traiter", "En attente", "SLA dépassé"].map(
        (s, i) => {
          const Icon = [Ticket, Inbox, Clock3, AlertTriangle][i],
            data = sets[i];
          const a = Array.from(
            { length: 14 },
            (_, j) =>
              data.filter(
                (t) => Math.floor((time() - t.created) / 43200) == 13 - j,
              ).length,
          );
          const pts = a.map((v, j) => [
            j * 8,
            33 - (v * 28) / Math.max(1, ...a),
          ]);
          const d = pts
            .map(([x, y], j) =>
              j
                ? "C" +
                  (x - 4) +
                  " " +
                  pts[j - 1][1] +
                  "," +
                  (x - 4) +
                  " " +
                  y +
                  "," +
                  x +
                  " " +
                  y
                : "M0 " + y,
            )
            .join(" ");
          return (
            <button key={s} className={"kpi color" + i} onClick={() => pick(i)}>
              <span>
                <i>
                  <Icon />
                </i>
                {s}
              </span>
              <strong>{data.length}</strong>
              <svg
                role="img"
                aria-label="Créations par demi-journée sur 7 jours"
                viewBox="0 0 104 40"
              >
                <defs>
                  <linearGradient id={"g" + i} x2="0" y2="1">
                    <stop stopColor="currentColor" stopOpacity=".22" />
                    <stop offset="1" stopColor="currentColor" stopOpacity="0" />
                  </linearGradient>
                </defs>
                <path d={d + " V40 H0Z"} fill={"url(#g" + i + ")"} />
                <path d={d} fill="none" stroke="currentColor" strokeWidth="2" />
              </svg>
            </button>
          );
        },
      )}
    </div>
  );
}
function Board({ ctx }: any) {
  const { staff, me, list, open, newTicket, tab, T } = ctx;
  const [q, Q] = state(""),
    [filters, F] = state(false),
    [f, change] = state<any>({}),
    [pg, P] = state(0),
    [sort, S] = state("Récents");
  const sets = [
    list,
    list.filter((t) => ["Nouveau", "Ouvert"].includes(t.status)),
    list.filter((t) => t.status == "En attente"),
    list.filter(late),
    list.filter((t) => t.agent == me.user.id),
    list.filter((t) => !t.agent),
    list.filter((t) => t.resolved),
    list.filter((t) => t.escalated),
  ];
  const names = [
    "Tous",
    "À traiter",
    "En attente",
    "SLA dépassé",
    "Mes tickets",
    "Non attribués",
    "Résolus",
    "Escaladés",
  ];
  const data = sets[tab].filter(
    (t) =>
      norm(
        [id(t.id), t.subject, t.owner, t.description, t.assignee].join(" "),
      ).includes(norm(q)) &&
      Object.entries(f).every(
        ([k, v]) =>
          !v ||
          (k == "from"
            ? date(t.created) >= String(v)
            : k == "to"
              ? date(t.created) <= String(v)
              : t[k] == v),
      ),
  );
  if (sort == "Anciens") data.reverse();
  if (sort == "Échéance") data.sort((a, b) => a.due - b.due);
  const page = Math.min(pg, Math.max(0, Math.ceil(data.length / 10) - 1));
  function pick(i) {
    T(i);
    P(0);
    change({});
    Q("");
  }
  return (
    <>
      <div className="row heading">
        <h1>{staff ? "Tickets" : "Mes demandes"}</h1>
        <button className="primary" onClick={() => newTicket("")}>
          <Plus />
          Nouveau ticket
        </button>
      </div>
      <Kpis list={list} pick={pick} />
      <section className="board">
        <div className="tabs">
          {(staff ? [0, 4, 5, 7, 6] : [0, 1, 2, 6])
            .concat((staff ? [1, 2, 3] : [3]).includes(tab) ? [tab] : [])
            .map((i) => (
              <button
                key={i}
                className={tab == i ? "active" : ""}
                onClick={() => pick(i)}
              >
                {names[i]}
                <small>{sets[i].length}</small>
              </button>
            ))}
        </div>
        <div className="toolbar">
          <div className="search">
            <Search />
            <input
              aria-label="Rechercher"
              placeholder="Rechercher un ticket…"
              value={q}
              onChange={(e) => {
                Q(e.target.value);
                P(0);
              }}
            />
          </div>
          <button
            onClick={() => F(!filters)}
            className={filters ? "chosen" : ""}
          >
            <SlidersHorizontal />
            Filtres {Object.values(f).filter(Boolean).length || ""}
          </button>
          <label className="sort">
            <ArrowDownUp />
            <select
              aria-label="Trier"
              value={sort}
              onChange={(e) => S(e.target.value)}
            >
              {["Récents", "Anciens", "Échéance"].map((s) => (
                <option key={s}>{s}</option>
              ))}
            </select>
          </label>
        </div>
        {filters && (
          <div className="filters">
            {["status", "priority", "category", "from", "to"].map((k, j) => {
              const props = {
                value: f[k] || "",
                onChange: (e: any) => {
                  change({ ...f, [k]: e.target.value });
                  P(0);
                },
              };
              return (
                <label key={k}>
                  {["Statut", "Priorité", "Catégorie", "Du", "Au"][j]}
                  {j < 3 ? (
                    <select {...props}>
                      <option value="">Tout</option>
                      {[me.states, me.priorities, me.categories][j].map((s) => (
                        <option key={s}>{s}</option>
                      ))}
                    </select>
                  ) : (
                    <input type="date" {...props} />
                  )}
                </label>
              );
            })}
            <button className="link" onClick={() => pick(0)}>
              Effacer
            </button>
          </div>
        )}
        <div className="tablewrap">
          <table>
            <thead>
              <tr>
                <th>Ticket</th>
                <th>Statut</th>
                <th>Priorité</th>
                <th>Catégorie</th>
                <th>Agent</th>
                <th>Activité</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {data.slice(10 * page, 10 * page + 10).map((t) => (
                <tr key={t.id} onClick={() => open(t.id)}>
                  <td>
                    <button className="subject">{t.subject}</button>
                    <div className="sub">
                      {id(t.id)} <span>·</span> {t.owner}
                      {!!t.escalated && <ArrowUpRight />}
                    </div>
                  </td>
                  <td>
                    <Status s={t.status} />
                  </td>
                  <td>
                    <Priority p={t.priority} />
                  </td>
                  <td>{t.category}</td>
                  <td>
                    {t.assignee ? (
                      <span title={t.assignee}>
                        <Avatar name={t.assignee} />
                      </span>
                    ) : (
                      <span className="av empty">
                        <UserRound />
                      </span>
                    )}
                  </td>
                  <td
                    className={late(t) ? "danger" : ""}
                    title={stamp(t.updated)}
                  >
                    {late(t) && <Clock3 />} {duration(time() - t.updated)}
                  </td>
                  <td>
                    <ChevronRight />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {!data.length && <p className="blank">Aucun ticket dans cette vue.</p>}
        <div className="row pager">
          <span>
            {data.length ? 10 * page + 1 : 0} –{" "}
            {Math.min(data.length, 10 * page + 10)} sur {data.length} tickets
          </span>
          <div className="flex">
            <button
              aria-label="Précédent"
              disabled={!page}
              onClick={() => P(page - 1)}
            >
              <ChevronLeft />
            </button>
            <button
              aria-label="Suivant"
              disabled={(page + 1) * 10 >= data.length}
              onClick={() => P(page + 1)}
            >
              <ChevronRight />
            </button>
          </div>
        </div>
      </section>
    </>
  );
}
async function upload(path: string, file: File) {
  const form = new FormData();
  form.set("file", file);
  return api(path, form);
}
function Create({ ctx, body, close }: any) {
  const [busy, B] = state(false);
  async function submit(e: any) {
    const x: any = values(e),
      file = x.file;
    delete x.file;
    if (x.customer) x.customer = +x.customer;
    B(true);
    try {
      const i = await api("tickets", x);
      if (file.size)
        try {
          await upload("tickets/" + i + "/files", file);
        } catch (e) {
          announce("Ticket créé sans fichier. " + e.message);
        }
      close();
      ctx.T(0);
      await ctx.reload();
      ctx.open(i);
    } finally {
      B(false);
    }
  }
  return (
    <Modal title="Nouveau ticket" close={close}>
      <form onSubmit={submit}>
        {ctx.staff && (
          <label>
            Client
            <select required name="customer">
              <option value="">Choisir un client</option>
              {ctx.me.people
                .filter((u) => u.role == "Client")
                .map((u) => (
                  <option key={u.id} value={u.id}>
                    {u.name}
                  </option>
                ))}
            </select>
          </label>
        )}
        <label>
          Objet
          <input
            required
            autoFocus
            name="subject"
            defaultValue={body.slice(0, 100)}
            maxLength={150}
            placeholder="Résumez votre demande"
          />
        </label>
        <label>
          Description
          <textarea
            name="body"
            defaultValue={body}
            placeholder="Décrivez le problème et les étapes déjà essayées…"
            rows={5}
            required
            maxLength={12000}
          />
        </label>
        <label>
          Catégorie
          <select name="category">
            <option value="">Détection automatique</option>
            {ctx.me.categories.map((s) => (
              <option key={s}>{s}</option>
            ))}
          </select>
        </label>
        <label>
          Pièce jointe facultative · 5 Mo
          <input type="file" name="file" accept=".pdf,.txt,.jpg,.jpeg,.png" />
        </label>
        <button className="primary" disabled={busy}>
          Créer le ticket
          <ArrowRight />
        </button>
      </form>
    </Modal>
  );
}
function Sources({ a }: any) {
  return (
    <>
      {a.sources.map((r) => (
        <details key={r.id}>
          <summary>
            <BookOpen /> {r.title} · v{r.version}
          </summary>
          <p className="pre">{r.passage}</p>
        </details>
      ))}
    </>
  );
}
function Detail({ ctx, num }: any) {
  const { me, staff, lead, list, reload, nav } = ctx;
  const [t, D] = state<any>(),
    [body, B] = state(""),
    [internal, N] = state(false),
    [a, A] = state<any>(),
    [busy, W] = state(false),
    [used, U] = state(0),
    [wait, H] = state(false);
  const path = "tickets/" + num;
  const refresh = async () => {
    try {
      D(await api(path));
      await reload();
    } catch (e) {
      nav("tickets");
      announce(e.message);
    }
  };
  effect(() => {
    refresh();
  }, [num]);
  if (!t) return <p>Chargement…</p>;
  const pred = t.prediction,
    info = list.find((v) => v.id == num) || {};
  async function update(data: any) {
    await api(path, data, "PATCH");
    H(false);
    await refresh();
  }
  async function suggest() {
    W(true);
    try {
      A(await api(path + "/suggest-reply", {}));
      U(0);
    } finally {
      W(false);
    }
  }
  async function send(e: any) {
    e.preventDefault();
    W(true);
    try {
      await api(path + "/messages", {
        body,
        internal,
        suggestion: internal ? 0 : used,
      });
      B("");
      if (!internal) {
        A(null);
        U(0);
      }
      await refresh();
    } finally {
      W(false);
    }
  }
  const valid = {
    Nouveau: ["Ouvert"],
    Ouvert: ["En attente", "Résolu"],
    "En attente": ["Ouvert", "Résolu"],
    Résolu: ["Fermé", "Ouvert"],
    Fermé: ["Ouvert"],
  };
  return (
    <>
      <button className="link back" onClick={() => nav("tickets")}>
        <ArrowLeft />
        Tickets / {id(num)}
      </button>
      <div className="row heading">
        <h1>{t.subject}</h1>
        <Status s={t.status} />
      </div>
      <div className="split">
        <div className="stack">
          <section className="pad">
            <div className="row">
              <h2>Conversation</h2>
              <button
                className="icon"
                aria-label="Actualiser"
                onClick={refresh}
              >
                <RefreshCw />
              </button>
            </div>
            {[
              {
                name: info.owner || me.user.name,
                role: "Client",
                body: t.description,
                created: t.created,
              },
              ...t.messages,
            ].map((m, j) =>
              m.kind == "event" ? (
                <p className="event" key={j}>
                  {m.name} · {m.body} · {stamp(m.created)}
                </p>
              ) : (
                <article className={m.internal ? "private" : ""} key={j}>
                  <Avatar name={m.name} />
                  <div>
                    <strong>{m.name}</strong>{" "}
                    <small>
                      {m.internal ? "Note interne" : m.role} ·{" "}
                      {stamp(m.created)}
                    </small>
                    <div className="pre">{m.body}</div>
                  </div>
                </article>
              ),
            )}
            {t.files.map((f) => (
              <a className="file" key={f.id} href={"/api/files/" + f.id}>
                <Paperclip />
                {f.name}
              </a>
            ))}
          </section>
          {staff && t.status != "Fermé" && (
            <section className="pad assist">
              <div className="row">
                <h3>
                  <Sparkles />
                  Assistant IA
                </h3>
                <button disabled={busy} onClick={suggest}>
                  {a ? "Réessayer" : "Suggérer une réponse"}
                </button>
              </div>
              {a && (
                <>
                  <p className="pre">
                    {a.reply ||
                      (a.state == "Erreur"
                        ? "Service indisponible. Rédigez votre réponse manuellement."
                        : "Réponse à rédiger par un agent. Cas sensible ou source insuffisante.")}
                  </p>
                  <Sources a={a} />
                  {a.reply && (
                    <div className="flex">
                      <button
                        className="primary"
                        onClick={() => {
                          N(false);
                          B(a.reply);
                          U(a.id);
                        }}
                      >
                        <PenLine />
                        Utiliser le brouillon
                      </button>
                      <button
                        onClick={async () => {
                          await api(path + "/feedback", {
                            suggestion: a.id,
                            feedback: "Rejetée",
                          });
                          if (used) B("");
                          U(0);
                          A(null);
                          announce("Avis enregistré");
                        }}
                      >
                        Rejeter
                      </button>
                    </div>
                  )}
                </>
              )}
            </section>
          )}
          {t.status != "Fermé" && (
            <section className={"pad " + (internal ? "private" : "")}>
              <form onSubmit={send}>
                {staff && (
                  <div className="flex">
                    <button
                      type="button"
                      className={!internal ? "chosen" : ""}
                      onClick={() => {
                        if (internal) {
                          N(false);
                          B("");
                        }
                      }}
                    >
                      Réponse publique
                    </button>
                    <button
                      type="button"
                      className={internal ? "chosen" : ""}
                      onClick={() => {
                        if (!internal) {
                          N(true);
                          B("");
                          U(0);
                        }
                      }}
                    >
                      <LockKeyhole />
                      Note interne
                    </button>
                  </div>
                )}
                <textarea
                  rows={5}
                  required
                  aria-label="Message"
                  placeholder={
                    internal
                      ? "Visible par l’équipe uniquement…"
                      : "Écrire une réponse…"
                  }
                  value={body}
                  onChange={(e) => B(e.target.value)}
                />
                <div className="row">
                  {staff && !internal && (
                    <select
                      className="template"
                      aria-label="Modèles"
                      value=""
                      onChange={(e) => {
                        B(e.target.value);
                        U(0);
                      }}
                    >
                      <option disabled value="">
                        Modèles
                      </option>
                      <option value="Bonjour, nous avons bien reçu votre demande et vérifions votre dossier.">
                        Accusé de réception
                      </option>
                      <option value="Bonjour, pouvez-vous préciser les étapes suivies et le message affiché ?">
                        Demande de précision
                      </option>
                    </select>
                  )}
                  <button className="primary" disabled={busy}>
                    <Send />
                    {internal
                      ? "Ajouter la note"
                      : used
                        ? "Valider et envoyer"
                        : "Envoyer"}
                  </button>
                </div>
              </form>
            </section>
          )}
          {!staff && t.resolved && !t.rating && (
            <section className="pad">
              <h3>Votre avis sur la résolution</h3>
              <form
                onSubmit={async (e) => {
                  const x = values(e);
                  await api(path + "/rate", { ...x, rating: +x.rating });
                  await refresh();
                }}
              >
                <select name="rating" aria-label="Note">
                  {[5, 4, 3, 2, 1].map((n) => (
                    <option key={n} value={n}>
                      {n} / 5
                    </option>
                  ))}
                </select>
                <input name="body" placeholder="Commentaire facultatif" />
                <button>Envoyer mon avis</button>
              </form>
            </section>
          )}
          {t.rating && (
            <section className="pad">
              <h3>
                <Star />
                {t.rating.rating} / 5
              </h3>
              <p>{t.rating.comment}</p>
            </section>
          )}
        </div>
        <aside className="stack">
          <section className="pad stack">
            <h2>Suivi du ticket</h2>
            {staff ? (
              <>
                {[
                  ["Statut", "status", [t.status, ...valid[t.status]]],
                  ["Priorité", "priority", me.priorities],
                  ["Catégorie", "category", me.categories],
                ].map(([label, k, options]: any) => (
                  <label key={k}>
                    {label}
                    <select
                      aria-label={label}
                      value={t[k]}
                      onChange={(e) =>
                        e.target.value == "En attente"
                          ? H(true)
                          : update({ [k]: e.target.value })
                      }
                    >
                      {options.map((s) => (
                        <option key={s}>{s}</option>
                      ))}
                    </select>
                  </label>
                ))}
                {lead ? (
                  <label>
                    Agent
                    <select
                      value={t.agent || ""}
                      onChange={(e) =>
                        update({ agent: +e.target.value || null })
                      }
                    >
                      <option value="">Non attribué</option>
                      {me.people
                        .filter((u) => u.role != "Client")
                        .map((u) => (
                          <option key={u.id} value={u.id}>
                            {u.name}
                          </option>
                        ))}
                    </select>
                  </label>
                ) : t.agent ? (
                  <span>{info.assignee}</span>
                ) : (
                  <button onClick={() => update({ agent: me.user.id })}>
                    Me l’attribuer
                  </button>
                )}
                <button
                  disabled={!!t.escalated && !lead}
                  onClick={() => update({ escalated: !t.escalated })}
                >
                  <ArrowUpRight />
                  {t.escalated
                    ? lead
                      ? "Lever l’escalade"
                      : "Escaladé"
                    : "Escalader"}
                </button>
              </>
            ) : (
              <>
                <Priority p={t.priority} />
                <span>
                  {t.category} · {info.assignee || "Non attribué"}
                </span>
              </>
            )}
            <div className={late(t) ? "danger" : ""}>
              <h3>
                <Clock3 />
                Délais SLA
              </h3>
              <p>
                Première réponse {t.first_reply ? "le" : "avant le"}{" "}
                {stamp(t.first_reply || t.reply_due)}
              </p>
              {t.resolved ? "Résolution le " : "À résoudre avant le "}
              {stamp(t.resolved || t.due)}
            </div>
          </section>
          {staff && (
            <section className="pad assist">
              <h3>
                <Sparkles />
                Qualification IA
              </h3>
              <p>
                {pred.category} · {pred.confidence} % de confiance
              </p>
              <Priority p={pred.priority} />
              <p>{pred.reason}</p>
              {pred.signal && <p className="danger">{pred.signal}</p>}
              {(pred.category != t.category || pred.priority != t.priority) && (
                <button
                  onClick={() =>
                    update({ priority: pred.priority, category: pred.category })
                  }
                >
                  Appliquer les suggestions
                </button>
              )}
            </section>
          )}
          <section className="pad">
            <label>
              <Paperclip />
              Ajouter un fichier public
              <input
                type="file"
                accept=".pdf,.txt,.png,.jpg,.jpeg"
                onChange={async (e) => {
                  if (e.target.files?.length) {
                    await upload(path + "/files", e.target.files[0]);
                    await refresh();
                  }
                }}
              />
            </label>
          </section>
        </aside>
      </div>
      {wait && (
        <Modal title="Information attendue" close={() => H(false)}>
          <form
            onSubmit={(e) => update({ ...values(e), status: "En attente" })}
          >
            <input
              name="body"
              required
              placeholder="Motif visible par le client"
            />
            <button className="primary">Confirmer</button>
          </form>
        </Modal>
      )}
    </>
  );
}
function Knowledge({ ctx }: any) {
  const [items, I] = state([]),
    [q, Q] = state(""),
    [item, A] = state<any>(),
    [versions, V] = state([]),
    [archive, R] = state(false);
  const load = async () => I(await api("knowledge?q=" + encodeURIComponent(q)));
  effect(() => {
    let active = true;
    const timeout = setTimeout(async () => {
      const data = await api("knowledge?q=" + encodeURIComponent(q));
      if (active) I(data);
    }, 250);
    return () => {
      active = false;
      clearTimeout(timeout);
    };
  }, [q]);
  async function save(x) {
    await api(
      "knowledge" + (item.id ? "/" + item.id : ""),
      {
        subject: x.title,
        body: x.body,
        visibility: x.visibility,
        archived: !!x.archived,
      },
      item.id ? "PATCH" : "POST",
    );
    A(null);
    await load();
  }
  return (
    <>
      <div className="row heading">
        <h1>Base de connaissances</h1>
        {ctx.staff && (
          <button
            className="primary"
            onClick={() => {
              V([]);
              A({ title: "", body: "", visibility: "Interne" });
            }}
          >
            <Plus />
            Nouvel article
          </button>
        )}
      </div>
      <div className="toolbar kb">
        <div className="search">
          <Search />
          <input
            placeholder="Chercher une réponse…"
            value={q}
            onChange={(e) => Q(e.target.value)}
          />
        </div>
        {ctx.staff && (
          <button onClick={() => R(!archive)}>
            <Archive />
            {archive ? "Articles actifs" : "Archives"}
          </button>
        )}
      </div>
      <div className="stack">
        {items
          .filter((a: any) => !!a.archived == archive)
          .map((a: any) => (
            <section className="pad" key={a.id}>
              <div className="row">
                <h3>
                  <FileText />
                  {a.title}
                </h3>
                {ctx.staff && (
                  <button
                    onClick={async () => {
                      V(await api("knowledge/" + a.id));
                      A(a);
                    }}
                  >
                    Modifier
                  </button>
                )}
              </div>
              <p className="pre">{a.body}</p>
              <small>
                {a.visibility} · v{a.version} · {stamp(a.updated)}
              </small>
            </section>
          ))}
        {!items.some((a: any) => !!a.archived == archive) && (
          <p>Aucun article trouvé.</p>
        )}
      </div>
      {item && (
        <Modal
          title={item.id ? "Modifier l’article" : "Nouvel article"}
          close={() => A(null)}
        >
          <form
            onSubmit={(e) => {
              e.preventDefault();
              save(item);
            }}
          >
            <label>
              Titre
              <input
                required
                value={item.title}
                onChange={(e) => A({ ...item, title: e.target.value })}
              />
            </label>
            <label>
              Importer un document autorisé (PDF, TXT)
              <input
                type="file"
                accept=".pdf,.txt"
                onChange={async (e) => {
                  if (e.target.files?.length) {
                    const f = e.target.files[0];
                    A({
                      ...item,
                      title: item.title || f.name,
                      body: await upload("import", f),
                    });
                  }
                }}
              />
            </label>
            <label>
              Contenu
              <textarea
                required
                rows={7}
                value={item.body}
                onChange={(e) => A({ ...item, body: e.target.value })}
              />
            </label>
            <label>
              Visibilité
              <select
                value={item.visibility}
                onChange={(e) => A({ ...item, visibility: e.target.value })}
              >
                <option>Interne</option>
                <option>Public</option>
              </select>
            </label>
            <div className="row">
              {item.id && (
                <button
                  type="button"
                  onClick={() => save({ ...item, archived: !item.archived })}
                >
                  {item.archived ? "Restaurer" : "Archiver"}
                </button>
              )}
              <button className="primary">Enregistrer</button>
            </div>
            {versions.map((v: any) => (
              <details key={v.version}>
                <summary>
                  Version {v.version} · {stamp(v.updated)}
                </summary>
                {v.title}
                <p>{v.body}</p>
              </details>
            ))}
          </form>
        </Modal>
      )}
    </>
  );
}
function Chat({ ctx }: any) {
  const [log, L] = state<any[]>([]),
    [q, Q] = state(""),
    [busy, W] = state(false);
  async function send(body) {
    W(true);
    try {
      const a = await api("chat", { body });
      L([...log, { body, ...a }]);
      Q("");
    } finally {
      W(false);
    }
  }
  const bottom = useRef<HTMLDivElement>(null);
  effect(() => {
    if (log.length) bottom.current?.scrollIntoView({ behavior: "smooth" });
  }, [log]);
  return (
    <div className="chat">
      <h1>Assistant FAQ</h1>
      <section className="pad stack">
        <h2>
          <Sparkles />
          Comment puis-je vous aider ?
        </h2>
        <span>Je recherche chaque réponse dans les articles publics.</span>
        {!log.length &&
          [
            "Comment retrouver ma facture ?",
            "Où est mon colis ?",
            "J’ai oublié mon mot de passe",
          ].map((s) => (
            <button key={s} onClick={() => send(s)}>
              {s}
            </button>
          ))}
        {log.map((m, j) => (
          <div key={j}>
            <p className="question">{m.body}</p>
            <p>
              {m.reply ||
                "Je ne peux pas confirmer de réponse. Transmettez cette question à un agent."}
            </p>
            <Sources a={m} />
            <button className="link" onClick={() => ctx.newTicket(m.body)}>
              Transférer au support
              <ArrowRight />
            </button>
          </div>
        ))}
        <div ref={bottom} />
        <form
          onSubmit={(e) => {
            e.preventDefault();
            send(q);
          }}
        >
          <input
            placeholder="Votre question…"
            required
            value={q}
            onChange={(e) => Q(e.target.value)}
          />
          <button className="primary" disabled={busy}>
            <Send />
            Poser ma question
          </button>
        </form>
      </section>
    </div>
  );
}
function Reports({ ctx }: any) {
  const [a, A] = state<any>();
  effect(() => {
    api("analytics/overview").then(A);
  }, []);
  if (!a) return <p>Chargement…</p>;
  const cards = [
    ["Tickets", a.total],
    ["Première réponse", a.reply != null ? duration(a.reply * 60) : "—"],
    ["Résolution", a.resolve != null ? duration(a.resolve * 60) : "—"],
    ["Satisfaction", a.rating ? a.rating + " / 5" : "—"],
  ];
  return (
    <>
      <div className="row heading">
        <h1>Tableau de bord</h1>
        {ctx.lead && (
          <a className="primary" href="/api/export">
            <Download />
            Exporter en CSV
          </a>
        )}
      </div>
      <div className="kpis">
        {cards.map(([k, v]) => (
          <section key={k} className="pad">
            {k}
            <h1>{v}</h1>
          </section>
        ))}
      </div>
      <div className="reports">
        {[
          ["days", "Créations sur 7 jours · UTC"],
          ["categories", "Catégories"],
          ["statuses", "Statuts"],
          ["workload", "Tickets actifs par agent"],
          ["response_sla", "SLA de première réponse"],
          ["resolution_sla", "SLA de résolution"],
          ["ai", "Assistance IA"],
        ].map(([k, title]) => {
          const entries = Object.entries(a[k]) as [string, number][];
          return (
            <section className="pad" key={k}>
              <h2>{title}</h2>
              {entries.map(([s, v]) => (
                <div className="bar" key={s}>
                  <span>{s}</span>
                  <div>
                    <b
                      style={{
                        width:
                          (v * 100) / Math.max(1, ...entries.map((e) => e[1])) +
                          "%",
                      }}
                    />
                  </div>
                  <strong>{v}</strong>
                </div>
              ))}
              {!entries.length && <p>Aucune donnée</p>}
              {k == "ai" && (
                <p>
                  {a.model} · {a.calls} appels locaux · P90 {a.p90 ?? "—"} ms ·
                  0 € d’API
                </p>
              )}
            </section>
          );
        })}
        <section className="pad">
          <h2>Lecture des indicateurs</h2>
          <p>
            Les délais moyens incluent les tickets ayant atteint l’étape
            correspondante. Les engagements courent en continu depuis la
            création, y compris en attente.
          </p>
          <p>
            Les indicateurs couvrent tout l’historique, sauf le graphique
            hebdomadaire.
          </p>
        </section>
      </div>
    </>
  );
}
function Admin({ ctx }: any) {
  const [data, D] = state<any>(),
    [tab, T] = state(0);
  const load = () => api("admin").then(D);
  effect(() => {
    load();
  }, []);
  async function patch(i, x) {
    await api("admin/" + i, x, "PATCH");
    await load();
    await ctx.reload();
    announce("Modification enregistrée");
  }
  return (
    <>
      <h1 className="heading">Administration</h1>
      <section>
        <div className="tabs">
          {["Utilisateurs", "Politiques SLA", "Journal d’audit"].map((s, j) => (
            <button
              key={s}
              className={tab == j ? "active" : ""}
              onClick={() => T(j)}
            >
              {s}
            </button>
          ))}
        </div>
        <div className="pad stack">
          {data &&
            (tab == 0 ? (
              data.users.map((u) => (
                <div className="row" key={u.id}>
                  <div>
                    {u.name}
                    <br />
                    <small>{u.email}</small>
                  </div>
                  <select
                    className="template"
                    aria-label={u.name}
                    disabled={u.id == ctx.me.user.id}
                    value={u.role}
                    onChange={(e) => patch(u.id, { role: e.target.value })}
                  >
                    {roles.map((r) => (
                      <option key={r}>{r}</option>
                    ))}
                  </select>
                </div>
              ))
            ) : tab == 1 ? (
              <>
                <p>
                  Délais en minutes pour les nouveaux tickets et les changements
                  de priorité.
                </p>
                {data.sla.map((s, j) => (
                  <form
                    key={s.priority}
                    className="filters"
                    onSubmit={(e) => {
                      const x = values(e);
                      patch(j + 1, {
                        priority: s.priority,
                        reply: +x.reply,
                        resolve: +x.resolve,
                      });
                    }}
                  >
                    <Priority p={s.priority} />
                    <label>
                      Réponse
                      <input
                        required
                        type="number"
                        name="reply"
                        defaultValue={s.reply}
                      />
                    </label>
                    <label>
                      Résolution
                      <input
                        required
                        type="number"
                        name="resolve"
                        defaultValue={s.resolve}
                      />
                    </label>
                    <button>Enregistrer</button>
                  </form>
                ))}
              </>
            ) : (
              data.logs.map((l) => (
                <div className="row" key={l.id}>
                  <span>
                    {l.action} · {l.entity} {id(l.target)}
                  </span>
                  <small>
                    Utilisateur {l.actor} · {stamp(l.created)}
                  </small>
                </div>
              ))
            ))}
        </div>
      </section>
    </>
  );
}
function App() {
  const [me, M] = state<any>(),
    [demo, D] = state(false),
    [list, L] = state<any[]>([]),
    [page, G] = state(location.hash.slice(1) || "tickets"),
    [drawer, R] = state(false),
    [panel, P] = state(""),
    [body, B] = state(""),
    [toast, Z] = state(""),
    [tab, T] = state(0);
  announce = (s) => {
    const d = document.querySelector("dialog[open]");
    if (d) {
      let p =
        d.querySelector(".warn") || d.appendChild(document.createElement("p"));
      p.className = "warn danger";
      p.textContent = s;
    } else Z(s);
  };
  effect(() => {
    if (toast) {
      const t = setTimeout(() => Z(""), 4500);
      return () => clearTimeout(t);
    }
  }, [toast]);
  async function reload() {
    const [m, l] = await Promise.all([api("me"), api("tickets")]);
    M(m);
    L(l);
  }
  effect(() => {
    api("config").then((d) => D(d.demo));
    api("me")
      .then(async (m) => {
        L(await api("tickets"));
        M(m);
      })
      .catch(() => M(null));
    window.onhashchange = () => {
      G(location.hash.slice(1) || "tickets");
      window.scrollTo(0, 0);
    };
  }, []);
  effect(() => {
    if (!me) return;
    const t = setInterval(() => {
      if (!document.hidden) reload().catch(() => {});
    }, 45000);
    return () => clearInterval(t);
  }, [me?.user.id]);
  function nav(p) {
    location.hash = p;
    G(p);
    R(false);
    P("");
    window.scrollTo(0, 0);
  }
  const open = (i) => nav("tickets/" + i),
    newTicket = (s) => {
      B(s);
      P("new");
    };
  const msg = toast && (
    <div role="alert" className="toast" onClick={() => Z("")}>
      {toast}
    </div>
  );
  if (!me)
    return (
      <>
        {me === null && (
          <Login
            load={async () => {
              nav("tickets");
              T(0);
              await reload();
            }}
            demo={demo}
          />
        )}
        {msg}
      </>
    );
  const u = me.user,
    staff = u.role != "Client",
    lead = roles.indexOf(u.role) >= 2,
    ctx = { me, list, staff, lead, nav, open, newTicket, reload, tab, T },
    num = +page.split("/")[1];
  const links: any[] = [
    ["tickets", staff ? "Tickets" : "Mes demandes", Ticket],
    ...(staff ? [["reports", "Tableau de bord", LayoutDashboard]] : []),
    ["knowledge", "Base de connaissances", BookOpen],
    ["chat", "Assistant FAQ", Sparkles],
    ...(u.role == roles[3] ? [["admin", "Administration", Settings2]] : []),
  ];
  const close = () => P("");
  return (
    <div className="layout">
      {msg}
      {drawer && <div className="overlay" onClick={() => R(false)} />}
      <nav className={drawer ? "visible" : ""}>
        <Brand />
        <div className="group">Espace {u.role.toLowerCase()}</div>
        {links.map(([p, s, Icon]) => (
          <button
            key={p}
            className={page.split("/")[0] == p ? "selected" : ""}
            onClick={() => {
              if (p == "tickets") {
                T(0);
                reload();
              }
              nav(p);
            }}
          >
            <Icon />
            {s}
            {p == "tickets" && <small>{list.length}</small>}
          </button>
        ))}
        {staff && (
          <>
            <div className="group">Vues rapides</div>
            {[
              ["Non attribués", 5],
              ["SLA dépassé", 3],
              ["Escaladés", 7],
            ].map(([s, i]: any, j) => (
              <button
                key={s}
                onClick={() => {
                  T(i);
                  nav("tickets");
                }}
              >
                <i className={"dot dot" + j} />
                {s}
                <small>
                  {
                    list.filter([(t) => !t.agent, late, (t) => t.escalated][j])
                      .length
                  }
                </small>
              </button>
            ))}
          </>
        )}
        <div className="grow" />
        <button onClick={() => P("help")}>
          <LifeBuoy />
          Aide
        </button>
        <button className="profile" onClick={() => P("user")}>
          <Avatar name={u.name} />
          <div>
            {u.name}
            <div className="sub">{u.role}</div>
          </div>
          <ChevronDown />
        </button>
      </nav>
      <div className="workspace">
        <header>
          <button
            className="icon mobile"
            aria-label="Menu"
            onClick={() => R(true)}
          >
            <Menu />
          </button>
          <div className="flex">
            <span>{staff ? "Espace support" : "Portail client"}</span>
            <ChevronRight />
            {links.find((l) => l[0] == page.split("/")[0])?.[1]}
          </div>
          <div className="flex">
            {demo && <small className="demo">Démo</small>}
            <button
              className="icon bell"
              aria-label="Notifications"
              onClick={() => P("bell")}
            >
              <Bell />
              {me.notices.some((n) => !n.seen) && <i />}
            </button>
            <button
              className="icon"
              aria-label="Profil"
              onClick={() => P("user")}
            >
              <Avatar name={u.name} />
            </button>
          </div>
        </header>
        <main className="content">
          {page == "reports" && staff ? (
            <Reports ctx={ctx} />
          ) : page == "admin" && u.role == roles[3] ? (
            <Admin ctx={ctx} />
          ) : page == "knowledge" ? (
            <Knowledge ctx={ctx} />
          ) : page == "chat" ? (
            <Chat ctx={ctx} />
          ) : num ? (
            <Detail ctx={ctx} key={num} num={num} />
          ) : (
            <Board ctx={ctx} key={tab} />
          )}
        </main>
      </div>
      {panel == "new" && <Create ctx={ctx} body={body} close={close} />}
      {panel == "user" && (
        <Modal title="Mon profil" close={close}>
          <p>
            {u.email} · {u.role}
          </p>
          <form
            onSubmit={async (e) => {
              await api("me", values(e), "PATCH");
              await reload();
              close();
            }}
          >
            <label>
              Nom complet
              <input name="name" required defaultValue={u.name} />
            </label>
            <button>Enregistrer</button>
          </form>
          <hr />
          <button
            className="danger"
            onClick={async () => {
              await api("auth/logout", {});
              nav("tickets");
              location.reload();
            }}
          >
            <LogOut />
            Se déconnecter
          </button>
        </Modal>
      )}
      {panel == "bell" && (
        <Modal title="Notifications" close={close}>
          <div className="stack">
            {me.notices.map((n) => (
              <button key={n.id} onClick={() => open(n.ticket)}>
                {!n.seen && "• "}
                {id(n.ticket)} · {n.body} · {stamp(n.created)}
              </button>
            ))}
            {me.notices.length ? (
              <button
                className="link"
                onClick={async () => {
                  await api("me", {}, "PATCH");
                  await reload();
                }}
              >
                Tout marquer comme lu
              </button>
            ) : (
              <p>Vous êtes à jour.</p>
            )}
          </div>
        </Modal>
      )}
      {panel == "help" && (
        <Modal title="Aide" close={close}>
          <p>
            Consultez la base de connaissances ou posez une question à
            l’assistant FAQ. Le bouton « Nouveau ticket » permet d’ouvrir une
            demande avec un fichier PDF, TXT, JPEG ou PNG de 5 Mo maximum.
          </p>
          {staff && (
            <p>
              Ouvrez un ticket pour vérifier la priorité, consulter les
              échéances et proposer une réponse. Les notes internes restent
              réservées à l’équipe. Relisez chaque réponse avant l’envoi.
            </p>
          )}
          <button onClick={() => nav("chat")}>
            <Sparkles />
            Assistant FAQ
          </button>
        </Modal>
      )}
    </div>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
