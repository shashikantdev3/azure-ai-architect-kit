# Module 14 challenges

Build one in your fork and send it back as a pull request. Claim it first with the **Claim a challenge** issue template. Workflow: [CONTRIBUTING.md](../../CONTRIBUTING.md). Levels are explained in [docs/role-levels.md](../../docs/role-levels.md).

## Challenges

### C14.1: Chat history that belongs to one user

**Cost:** Free tier | **Difficulty:** Advanced | **Level:** Senior

Fernhollow Assist forgets every question. Store conversations in Azure Cosmos DB.

**Done when:**

- An ADR explains the partition key, compared with at least one other, with the request units of the main operations.
- A user can never read the conversation of another user. A test tries it.
- Conversations expire by themselves, and one command deletes everything about one user.
- Only a managed identity can sign in; keys are off.
- It fits in the free tier, and the default setup of the kit still works without a database.

**Hints:** the user ID must come from the token (module 08), never from the request body.

### C14.2: From a scanned PDF to an answer

**Cost:** Free tier + Pay-as-you-go | **Difficulty:** Intermediate | **Level:** Architect

The kit reads only Markdown. Make it read PDFs with tables.

**Done when:** three made-up PDF manuals (one of them a scan, one with a table) are extracted, split and indexed; five new golden questions need the table; the page number is part of the source; the cost for 40,000 pages is calculated with a source and date; you show one extraction error and how you found it.

### C14.3: Compare the index with its source, and repair it

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Architect

A ledger can be wrong: somebody changes the index by hand, or a delete fails.

**Done when:** a script compares the real index with the source and lists missing, extra and outdated chunks; it repairs them with an option and only reports without it; it runs for the local store and for Azure AI Search with a fake in the tests; a scheduled workflow would raise an alert, and the runbook says what to do.

### C14.4: Data rules for every AI team

**Cost:** Local | **Difficulty:** Advanced | **Level:** Principal

Five teams want to connect their data to AI assistants.

**Done when:** a standard of at most three pages covers classes of data, allowed stores and model deployment types per class, owner, freshness, retention and deletion; it says who decides on exceptions; there is a one-page form that a team can fill in within 30 minutes; you tried it with two made-up Fernhollow teams and changed something because of it.
