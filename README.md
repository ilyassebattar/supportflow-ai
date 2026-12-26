<div align="center">

<img src="static/logo.svg" alt="" width="64">

# SupportFlow AI

**A French-language help desk where agents can check the source before sending a reply.**

[![Validation](https://github.com/ilyassebattar/supportflow-ai/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/ilyassebattar/supportflow-ai/actions/workflows/test.yml)
![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB)
![FastAPI](https://img.shields.io/badge/FastAPI-009688)
![React and TypeScript](https://img.shields.io/badge/React_19-TypeScript-3178C6)
![ONNX Runtime](https://img.shields.io/badge/MiniLM-ONNX_Runtime-5046E5)

[Run locally](#run-locally) · [Walkthrough](#try-a-ticket) · [Evaluation](#evaluation) · [Architecture](docs/Conception.md) · [Français](README.fr.md)

</div>

A customer asks how to download an invoice. SupportFlow classifies the ticket, sets a priority and finds the relevant FAQ passage. The agent can inspect the article version, edit the draft or reject it. If the customer asks for a refund instead, the assistant leaves the decision to the agent.

![A support agent reviewing a French password reset ticket, a suggested response, the cited FAQ version and service deadlines](docs/detail.png)

## Run locally

You need **64-bit Python 3.11** and an internet connection for the first installation. The repository includes the compiled React client. The local demo uses SQLite, fictional tickets and a CPU-based encoder. No cloud AI account is required.

```sh
git clone https://github.com/ilyassebattar/supportflow-ai.git
cd supportflow-ai
python models/fetch.py
python demarrer.py
```

Use `py -3.11` on Windows or `python3.11` on macOS/Linux if that is how you select Python 3.11.

1. [The download script](models/fetch.py) checks the model and tokenizer against their expected SHA-256 digests. Skip this step for a lightweight demo with lexical search.
2. [The launcher](demarrer.py) creates `.venv`, installs the pinned dependencies and opens [127.0.0.1:8765](http://127.0.0.1:8765). Windows users can also run `Demarrer.cmd`.
3. Select a role under **Accès démo**. Check [API health](http://127.0.0.1:8765/api/health) for `MiniLM-L12-int8` or the fallback `concepts-fr-v1`. Stop the server with Ctrl+C.

> [!IMPORTANT]
> This is a local student demo with shared test accounts. Keep it on localhost and use fictional data. The launcher always enables demo mode. The private `data/` directory can contain attachments, ticket history and a temporary password reset code.

## Try a ticket

| Role | What to try |
| --- | --- |
| **Client** | In **Assistant FAQ**, ask *Comment récupérer ma facture ?* Compare the answer with *Pouvez-vous rembourser mon achat ?* Then submit a ticket. |
| **Agent** | Find the ticket and choose **Me l’attribuer**. Add a **Note interne**, then select **Suggérer une réponse**. Expand the source, edit the suggested text and send the reply. |
| **Client** | Confirm the internal note is hidden. Once the agent resolves the ticket, rate the service. |
| **Superviseur** | Review the queue, reassign a ticket and export service metrics as CSV. |
| **Administrateur** | Check the audit log and configure response and resolution deadlines. |

Use separate browser profiles to act as customer and agent at the same time. The [French guide](README.fr.md) lists the demo accounts and setup options.

| Ticket queue | Supervisor dashboard |
| --- | --- |
| [![Queue with filters and service deadlines](docs/board.png)](docs/board.png) | [![Service performance by status, agent and category](docs/report.png)](docs/report.png) |

[Mobile view](docs/phone.png) · [Interactive API docs while running](http://127.0.0.1:8765/docs)

## How the assistant works

- **Routing.** A logistic regression classifier uses character TF-IDF features to predict one of five categories. Separate rules determine priority and provide a reason. Staff can correct both.
- **Retrieval.** The API selects the passages available to the current role. [MiniLM](https://huggingface.co/Xenova/paraphrase-multilingual-MiniLM-L12-v2) runs through ONNX Runtime on the CPU. Ranking combines embedding similarity (72%) with query term overlap (28%).
- **Drafting.** The default draft quotes a public passage inside a French reply template. The assistant withholds a draft for flagged sensitive requests, a weak match or a top result marked internal. An agent decides what to send. Optional local Ollama rewriting is disabled by default.

Start with [the AI code](intelligence.py), [API routes](main.py) or [the architecture and sequence diagrams](docs/Conception.md). The [SQL schema](schema.sql) and [storage layer](store.py) support SQLite locally and PostgreSQL with pgvector through [Docker Compose](compose.yaml).

## Evaluation

The [synthetic corpus](corpus.py) contains **70 training examples, 5 validation examples and 30 held-out tickets**. The FAQ check uses 12 separate questions.

| Check | Result | What was measured |
| --- | ---: | --- |
| TF-IDF + logistic regression | **0.9664** macro F1 | Ticket routing across five classes |
| MiniLM embeddings + logistic regression | **0.9329** macro F1 | Alternative classifier on the same split |
| FAQ retrieval | **9/9** | Expected public article ranked first |
| Abstention | **3/3** | No answer for two unrelated questions and a refund request |

The routing model missed one ticket. It classified *« Est-ce possible de régler en espèces »* as technical support instead of billing. The small synthetic test set gives a reproducible comparison. It cannot establish performance on real customers or how useful agents find the drafts.

[Confusion matrices and individual answers](docs/evaluation.json) · [Evaluation notebook](Evaluation.ipynb)

## Development and tests

After the first launch, activate the project environment with `.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` in Bash.

```sh
python -m pytest -q --cov=main --cov=store --cov=intelligence
python evaluate.py
```

The seven integration tests cover authentication, role boundaries, ticket handling, article access, administration, password resets and failure handling. The local run measured **93% statement coverage** across the three modules above. Running the evaluation updates `docs/evaluation.json`. Fetch the model first to reproduce the MiniLM comparison.

For UI changes, use **Node.js 24** and npm.

```sh
npm ci
npm run check
npm run build
```

To check the rebuilt UI with Chrome, start the demo, then run `npm install --no-save playwright` and `node tests/interface.cjs` in another terminal. The browser test checks three viewport widths, date filtering and ticket search.

## Team

| Contributor | Focus |
| --- | --- |
| [Ilyasse Battar](https://github.com/ilyassebattar) | AI and evaluation lead, ticket classification, priority rules, MiniLM retrieval, source selection, abstention and team coordination |
| Zakariya Zakar | FastAPI endpoints, database, sessions, permissions, ticket assignment and service deadlines |
| Yassine Fatanoui | React and TypeScript interfaces, API integration, filters and responsive layouts |

Built as a three-person academic project. Third-party notices are included for [MiniLM](models/LICENSE.txt), [Inter](docs/Inter-LICENSE.txt), [Lucide](docs/Lucide-LICENSE.txt) and [React](docs/React-LICENSE.txt).
