# Architecture

How Fernhollow Assist works in Azure, and why it is built this way. This page is for people who design systems. If you have not seen the app yet, [start it first](https://github.com/shashikantdev3/azure-ai-architect-kit#start-here).

**Nobody has deployed this to a real subscription yet.** The files are checked by tools and against Microsoft's documentation. [What is tested](../verification.md).

The two drawings follow **C4**, a common way to draw a system in levels, from far away to close up.

## The business problem

Fernhollow Wind Services (fictional) maintains onshore wind turbines. A technician who needs the torque of a bolt, or the rule for working in strong wind, has to find the right page in many manuals first. Fernhollow Assist answers their questions from the official documents, with citations. It should say "I don't know" when the documents do not cover a question; [the evaluation](../../eval/README.md) measures how often it does.

## The system from far away (C4 level 1)

```mermaid
flowchart TB
    tech([Field technician<br/>asks how-to and safety questions])
    desk([Support desk<br/>asks policy and approval questions])
    author([Document owner<br/>publishes manuals and policies])
    fa[Fernhollow Assist<br/>answers from company documents, with citations]
    entra[Microsoft Entra ID<br/>identities and tokens]
    foundry[Microsoft Foundry<br/>language and embedding models]

    tech --> fa
    desk --> fa
    author -->|Markdown documents| fa
    fa -->|tokens| entra
    fa -->|chat + embeddings| foundry
```

## The parts in Azure (C4 level 2)

This is the setup `payg`: everything in your own subscription, and you pay for what you use.

```mermaid
flowchart LR
    subgraph rg[Resource group rg-env]
        subgraph aca[Container Apps environment]
            api[API + chat page<br/>Python, FastAPI<br/>user-assigned managed identity]
        end
        acr[(Container Registry<br/>Basic)]
        search[(Azure AI Search<br/>index: fernhollow-docs<br/>keys off)]
        foundry[Foundry resource + project<br/>deployments: chat, embedding<br/>keys off]
        appi[Application Insights<br/>+ Log Analytics, 1 GB/day cap]
        budget{{Budget alert}}
    end
    browser([Browser]) -->|HTTPS| api
    api -->|Search Index Data Reader| search
    api -->|Foundry User, OpenAI User| foundry
    api -.->|traces, logs| appi
    acr -->|AcrPull| api
    hook[[postprovision hook<br/>runs on your machine]] -->|chunk, embed, upload| search
    hook --> foundry
```

### Request flow

1. The browser posts a question to `/api/chat`.
2. The API embeds the question with the embedding deployment.
3. It runs a **hybrid** query (keyword + vector, merged with Reciprocal Rank Fusion) on AI Search and takes the top 4 chunks.
4. A minimum score (`MIN_RETRIEVAL_SCORE`) can throw weak chunks away. If none is left, the app answers "I don't know" without calling the model. The stub uses this. In Azure it is not set, because a merged score only tells the rank of a chunk, and not how well it fits. There the system prompt tells the model to say "I don't know".
5. Otherwise it sends the system prompt, the numbered chunks and the question to the chat deployment.
6. It returns the answer and only the citations the model actually used.

### Ingestion flow

`src/fernhollow/ingest.py` reads `data/docs/*.md`, splits each document on headings (then on paragraphs for long sections), embeds the chunks in batches and uploads them. In `payg` the postprovision hook runs it from your machine with your own identity. In `secure` the app runs it on startup, because Search is private. Uploading a document by itself as soon as it changes is one of the [challenges](../challenges.md).

## Profiles change the deployment, not the code

A **profile** is the name of a setup. You choose one before you deploy.

| | free | payg | secure | full |
|---|---|---|---|---|
| Models | your machine (Ollama / Foundry Local) | Foundry, new or existing | Foundry, private endpoint | Foundry, new or existing; reserved capacity (PTU) optional |
| Search | Free tier | Free tier, any tier, or existing | Basic, private endpoint | Basic with 2 replicas, or existing |
| App | your machine | Container Apps, scales to zero | Container Apps in a VNet | Container Apps, always warm |
| Public access to Search and Foundry | on | on | **off** | on |

Any Azure profile can use existing model and search resources instead of new ones ([ADR 0008](adr/0008-bring-your-own-and-no-artificial-caps.md)).

Details: [../profiles.md](../profiles.md).

## Decisions

Each **ADR** (architecture decision record) is one page: what was decided, why, and what it costs you.

| ADR | Decision |
|---|---|
| [0001](adr/0001-container-apps-for-the-api.md) | Host the API on Azure Container Apps |
| [0002](adr/0002-ai-search-as-the-retrieval-store.md) | Use Azure AI Search with hybrid search as the retrieval store |
| [0003](adr/0003-models-over-plain-rest.md) | Call models and Search over plain REST with Entra ID |
| [0004](adr/0004-profiles-and-local-models.md) | One template with profiles; Ollama for the local path |
| [0005](adr/0005-identity-only-no-keys.md) | Managed identity only, keys turned off |
| [0006](adr/0006-plain-bicep-with-azd.md) | Plain Bicep modules deployed with azd |
| [0007](adr/0007-ingestion-as-a-script-first.md) | Ingestion as a script first, event-driven later |
| [0008](adr/0008-bring-your-own-and-no-artificial-caps.md) | Bring your own resources, and no artificial caps |
| [0009](adr/0009-dotnet-twin-of-the-reference-app.md) | A second version of the app in C#, so far only for your own computer |
| [0010](adr/0010-agents-in-dotnet-with-agent-framework.md) | Build .NET agents with Microsoft Agent Framework, not Semantic Kernel |

## Reviews and models

- [Well-Architected review](waf-review.md)
- [Threat model](threat-model.md)
- [HA/DR note](ha-dr.md)
- [Cost model per profile](../costs.md)
- [Evaluation results](../../eval/README.md)
