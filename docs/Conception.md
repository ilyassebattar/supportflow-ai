# SupportFlow AI • Conception technique

Les diagrammes se rendent dans un lecteur Markdown compatible Mermaid. Le schéma exécutable est dans schema.sql et son adaptation PostgreSQL dans store.init.

## Architecture

```mermaid
flowchart TB
    UI[React et TypeScript] -->|Cookie de session et JSON| API[FastAPI]
    API --> AUTH[Argon2 et contrôles de rôle]
    API --> METIER[Tickets, délais et audit]
    API --> FAQ[Articles et versions]
    API --> IA[Classification et recherche]
    METIER --> DB[(SQLAlchemy et SQLite ou PostgreSQL)]
    FAQ --> DB
    IA -->|Passages autorisés| DB
    IA --> EMB[MiniLM ONNX local]
    IA --> CL[TF-IDF et régression logistique]
    IA -. Extrait public facultatif .-> OL[Ollama local]
```

## Diagramme de classes

```mermaid
classDiagram
    User "1" --> "*" Session
    User "1" --> "*" Ticket : demande
    User "0..1" --> "*" Ticket : traite
    User "1" --> "*" Audit : effectue
    User "1" --> "*" Notice : reçoit
    Ticket "1" --> "*" Notice
    Ticket "1" --> "*" Message
    User "1" --> "*" Message : rédige
    Ticket "1" --> "*" Fichier
    User "1" --> "*" Fichier : dépose
    Ticket "1" --> "0..1" Satisfaction
    Ticket "*" --> "1" SLA
    Ticket "1" --> "*" Prediction
    Ticket "0..1" --> "*" Suggestion : ticket ou FAQ
    Article "1" --> "*" Version
    Article "1" --> "*" Passage
    Suggestion ..> Passage : références JSON
    class Ticket {
        int id
        string subject
        string description
        string priority
        string category
        string status
        int reply_due
        int due
        int resolved
    }
    class Message {
        string body
        bool internal
        int created
    }
    class Article {
        string visibility
        int version
        bool archived
    }
    class Passage {
        string passage
        vector embedding
    }
```

## Séquence de traitement

```mermaid
sequenceDiagram
    actor C as Client
    participant A as API
    participant I as IA locale
    participant B as Base
    actor G as Agent
    C->>A: Créer le ticket
    A->>I: Objet et description
    I-->>A: Catégorie, confiance et priorité ou repli
    A->>B: Ticket, échéances et prédiction
    A-->>C: Numéro
    G->>A: Demander un brouillon
    A->>B: Lire les passages autorisés
    A->>I: Rechercher les sources
    alt Article public pertinent
        I-->>A: Proposition et source
    else Source insuffisante ou cas sensible
        I-->>A: Abstention
    end
    A->>B: Tracer le résultat
    A-->>G: Afficher pour vérification
    G->>A: Envoyer la réponse relue
    A->>B: Enregistrer le message et notifier
    C->>A: Consulter la conversation publique
```

## Cycle de vie

```mermaid
stateDiagram-v2
    [*] --> Nouveau
    Nouveau --> Ouvert
    Ouvert --> Attente : motif externe obligatoire
    Attente --> Ouvert : reprise ou retour client
    Attente --> Resolu
    Ouvert --> Resolu
    Resolu --> Ouvert : reprise ou retour client
    Resolu --> Ferme
    Ferme --> Ouvert : personnel autorisé
```

L’escalade reste indépendante du statut. Les notes internes et les changements de qualification sont visibles par le personnel. Chaque changement de priorité recalcule les deux échéances à partir de la création. Les changements de politique ne modifient pas les échéances déjà enregistrées.

## Vues de référence

![File](board.png)
![Échange et source](detail.png)
![Indicateurs](report.png)
![Mobile](phone.png)
