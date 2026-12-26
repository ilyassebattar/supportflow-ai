# SupportFlow AI

[English](README.md) · [Architecture](docs/Conception.md) · [Évaluation](docs/evaluation.json) · [Équipe](README.md#team)

SupportFlow aide une équipe à trier les tickets et à chercher des réponses dans sa FAQ. Pour une question sur une facture, l’agent peut lire le passage retenu, vérifier sa source et adapter le brouillon. Pour une demande de remboursement, l’assistant s’abstient et laisse la décision à l’agent.

![Brouillon de réponse, source et délais de traitement](docs/detail.png)

## Installation rapide

```sh
git clone https://github.com/ilyassebattar/supportflow-ai.git
cd supportflow-ai
python models/fetch.py
python demarrer.py
```

Sur Windows, remplacer `python` par `py -3.11` si nécessaire. Le téléchargement du modèle est facultatif. Sans MiniLM, la recherche utilise un encodeur lexical. Le client React est déjà compilé. Ouvrir [la démo locale](http://127.0.0.1:8765) et choisir un rôle dans **Accès démo**.

> [!IMPORTANT]
> Les comptes de démonstration sont partagés. Utiliser uniquement des données fictives et garder le serveur en local.

## Résultats

Le classifieur TF-IDF a obtenu un F1 macro de **0,9664** sur 30 tickets synthétiques de test. Il a classé une question sur le paiement en espèces dans la catégorie technique au lieu de la facturation. Sur 12 questions distinctes, le moteur de recherche a retrouvé les neuf articles attendus et s’est abstenu trois fois. Ces résultats ne permettent pas de prédire la qualité des réponses en conditions réelles.

## Démarrer sur Windows

1. Depuis la racine du dépôt, utiliser Python 3.11 x64. Pour activer la recherche sémantique, exécuter la commande de téléchargement ci-dessus.
2. Double-cliquer sur **Demarrer.cmd** ou exécuter `py -3.11 demarrer.py`. Sur une nouvelle machine, le premier lancement installe les dépendances dans .venv avec Internet. En cas de changement de dépendances, relancer `.venv\Scripts\python -m pip install -r requirements.txt`.
3. Ouvrir http://127.0.0.1:8765 puis sélectionner un rôle sous **Accès démo**. Le menu du profil permet de se déconnecter. Pour un essai simultané, utiliser deux profils de navigateur distincts.
4. Le processus lancé dans la console s’arrête avec Ctrl+C. Si le site tourne déjà, le lanceur ouvre simplement le navigateur. Le fichier SQLite data/demo.db persiste. Pour recommencer, serveur arrêté, renommer le dossier data et relancer.

Les quatre comptes partagent le mot de passe de démonstration `SupportFlow!26`.

| Rôle | Adresse | Action à tester |
|---|---|---|
| Client | client@support.test | Envoyer une demande et évaluer la réponse |
| Agent | agent@support.test | Prendre le ticket et relire un brouillon |
| Superviseur | super@support.test | Réaffecter un dossier et exporter les indicateurs |
| Administrateur | admin@support.test | Modifier un rôle ou les délais SLA et examiner le journal |

L’inscription crée un client. En démo sans SMTP, le dernier code de réinitialisation est écrit dans data/reset.txt sur le serveur pendant sa période d’utilisation. Il expire après 20 minutes et devient inutilisable après validation. Ne pas partager ce dossier.

## Parcours conseillé

1. En client, demander « Comment télécharger ma facture ? » dans Assistant FAQ. Vérifier la source. Essayer « Je demande un remboursement » puis transférer la question au support. Le transfert prépare une demande que le client doit confirmer.
2. Pour reproduire la vidéo, ouvrir aussi un ticket « Retrouver ma facture de novembre » et demander le téléchargement PDF. La catégorie peut rester automatique.
3. En agent, chercher l’objet puis cliquer sur **Me l’attribuer**. Vérifier catégorie, confiance et priorité. Essayer une note interne. Cliquer sur **Suggérer une réponse**, déplier la source, choisir **Utiliser le brouillon**, personnaliser et valider. Une note interne ne démarre pas la première réponse.
4. Passer à **Résolu**. En client, contrôler que la note reste invisible et déposer une note de satisfaction. Une réponse client en attente ou après résolution rouvre le ticket. Seul le personnel peut rouvrir un ticket fermé.
5. En supervision, ouvrir le tableau de bord et télécharger le rapport agrégé. En administration, vérifier le journal. Pour le dossier sensible, tester l’escalade et l’absence de réponse automatique.

## Installation technique

Depuis la racine du projet, utiliser un environnement Python 3.11 dédié. La version locale utilise SQLite, l’heure Unix en secondes et une seule instance applicative.

```sh
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# Linux ou macOS dans un shell compatible
# source .venv/bin/activate
python -m pip install -r requirements.txt
python models/fetch.py
python -m uvicorn main:app --host 127.0.0.1 --port 8765 --no-access-log
```

Pour le développement, `python -m uvicorn main:app --host 127.0.0.1 --port 8765 --no-access-log` utilise support.db par défaut. Définir DATABASE_URL=sqlite:///data/demo.db pour retrouver la base du lanceur. L’API interactive est sous /docs. Les écritures exigent l’en-tête X-SupportFlow de valeur 1 et, après connexion, le cookie sf. Le schéma OpenAPI est sous /openapi.json.

Pour modifier le client, utiliser Node.js 24 et npm, puis `npm ci`, `npm run check` et `npm run build`. Le contrôle TypeScript ignore les déclarations des bibliothèques, notamment l’ancien type ReactSVG de Lucide. Les fichiers compilés dans static sont déjà utilisables sans Node.

## Conteneurs et exploitation

Le fichier compose.yaml fournit PostgreSQL 16 avec pgvector et un service web sur le port local 8766. Docker Compose n’était pas installé sur la machine de recette. Pour tester sur un poste équipé, créer un fichier .env contenant DB_PASSWORD avec une valeur aléatoire alphanumérique longue, puis exécuter `docker compose up --build -d`, `docker compose ps` et ouvrir http://127.0.0.1:8766. Les données restent dans le volume pgdata après `docker compose down`. Vérifier /api/health et les journaux avec `docker compose logs web`.

Le lanceur Windows force le mode de démonstration. Pour une instance isolée sans comptes de démonstration, utiliser directement Uvicorn ou Compose avec une **nouvelle base vide**, DEMO=0, ADMIN_EMAIL et ADMIN_PASSWORD (14 caractères minimum). Basculer DEMO sur une base existante conserve les comptes présents. Le premier administrateur doit créer la FAQ puis promouvoir les agents inscrits. L’adresse du premier administrateur doit être valide.

Avant toute exposition, placer un proxy HTTPS devant le serveur, définir SECURE_COOKIE=1, vérifier les limites de taille au proxy, désactiver l’accès public à la documentation technique et configurer SMTP_HOST, SMTP_FROM, SMTP_USER et SMTP_PASSWORD sur le serveur (STARTTLS, port 587). Transmettre explicitement ces variables au service Docker si nécessaire. Vérifier les droits et la conformité, prévoir une analyse antivirus des dépôts, des sauvegardes chiffrées et des alertes externes. Le contrôle de débit en mémoire convient à une seule instance. Ne pas charger de données réelles dans la démo.

## IA locale et évaluation

- corpus.py contient 70 exemples d’apprentissage, 5 de validation et 30 de test. Le classifieur est reconstruit au démarrage. Les corrections, décisions et brouillons validés restent consultables dans les tables métier et ne déclenchent aucun réentraînement automatique.
- Modèle sémantique issu de [Xenova/paraphrase-multilingual-MiniLM-L12-v2](https://huggingface.co/Xenova/paraphrase-multilingual-MiniLM-L12-v2), conversion ONNX quantifiée du modèle [sentence-transformers](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2). Voir models/LICENSE.txt et models/fetch.py pour les empreintes. Depuis Git, lancer `python models/fetch.py`. Un encodeur lexical de secours est utilisé si le modèle manque.
- Par défaut la réponse assemble un passage public et un cadre rédactionnel. Option expérimentale pour les agents, définir OLLAMA_MODEL avec le nom d’un modèle déjà installé dans Ollama sur la même machine. Seul le passage public sélectionné est proposé à une reformulation sur le port local 11434. Délai maximal de connexion ou lecture de 7 secondes, puis repli extractif. Cette variante n’a pas été mesurée. Aucun LLM ne publie de réponse sur un ticket.
- `python -m pytest -q --cov=main --cov=store --cov=intelligence` vérifie les API sur une base temporaire. `python evaluate.py` régénère docs/evaluation.json. `python benchmark.py` utilise le port 18766 libre et une base temporaire. Ouvrir Evaluation.ipynb dans Jupyter avec le même environnement pour explorer le détail.
- Consulter les [diagrammes et captures](docs/Conception.md), les [résultats détaillés](docs/evaluation.json) et le [notebook](Evaluation.ipynb).

## Sauvegarde

Depuis la racine, exécuter `python backup.py data/demo.db sauvegarde.db`, puis `python backup.py sauvegarde.db essai.db`. Le script utilise l’API SQLite, contrôle l’intégrité et les références et refuse une destination existante. Pour restaurer, arrêter l’application, conserver l’ancien dossier data à part, recréer data puis copier avec le script vers data/demo.db. Les pièces jointes sont dans la base. Pour PostgreSQL, utiliser pg_dump au format personnalisé et vérifier pg_restore dans une base indépendante munie de pgvector.

## Vérifier le navigateur

Sur un poste avec Chrome, installer Playwright dans le répertoire de développement avec `npm install --no-save playwright`, serveur de démonstration actif, puis exécuter `node tests/interface.cjs`. Ce scénario vérifie trois largeurs, le filtrage par date et la recherche. Les temps enregistrés lors de la recette dans docs/performance.txt sont exprimés en millisecondes. Ils incluent navigation, rechargement, apparition de la liste et chargement des polices. Les tests ne simulent pas une charge de production.
