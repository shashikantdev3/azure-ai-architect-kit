# Module 14, architect depth: Data for AI

For your second visit, after the tasks in [module 14](README.md). You need this page when you design such a system for real users, or before an interview.

**Push or pull.**

| | Push: your code writes to the index | Pull: an indexer of AI Search fetches |
|---|---|---|
| Good for | Fresh data within seconds, any source, your own splitting | Little code; Blob, SQL, Cosmos DB, OneLake |
| You own | Retries, deletes, embedding | The schedule, and a rule for deletes |
| Watch | 1,000 documents or 16 MB per batch | Deletes are **not** automatic; set up a deletion policy |

This kit pushes, because you can read every step ([data import](https://learn.microsoft.com/azure/search/search-what-is-data-import), page dated 2026-11-17).

**Three details in the code that save you later.**

- The ledger is saved after each new or changed document. A crash repeats a little work and loses none.
- If more than half of the documents have disappeared, the sync stops and asks. A wrong folder name must not empty the index.
- Another embedding model makes every vector useless, and another chunk size (`CHUNK_MAX_CHARS`) cuts every text at new places. In both cases the sync loads everything again and removes the old pieces. For a live system, build the new index beside the old one and then switch (module 13).

**Telling the app that something changed.** Three services, and people mix them up:

| Service | Everyday picture | Use it for |
|---|---|---|
| **Event Grid** | A doorbell | "A file arrived" |
| **Service Bus** | A task list at a desk | Work that must be done: one worker takes each item, in order if you ask for it |
| **Event Hubs** | A conveyor belt | Millions of sensor readings |

All three can deliver the same message twice. So the receiver must be **idempotent**: doing it twice gives the same result. The sync above is. Ingestion by events is challenge C04.4.

**The partition key.** Cosmos DB spreads records over partitions by one field. A good key has many values, spreads records and requests evenly, and is in most of your queries. With country as the key, all turbines land in one place, and this place becomes slow while the others sleep. The key of a container cannot be changed: you create a new container and copy. In the lab, `site` is fine for a few sites with some hundred turbines. For millions of records you would ask again.

**One store or two?** Cosmos DB, PostgreSQL and Azure SQL can also store vectors. One store means no second copy to update and erase. A search service gives better ranking and works over many sources. Check the size limits first. A vector index in pgvector takes 2,000 dimensions and one in Azure SQL 1,998. The large OpenAI embedding model makes 3,072, unless you ask for fewer ([choose a vector store](https://learn.microsoft.com/azure/architecture/guide/technology-choices/vector-search), page dated 2026-12-08). Challenge C03.1 measures it.

**PDFs, scans and photos.** Text must come out first. **Azure Document Intelligence** (old name: Form Recognizer) reads text, tables and forms: from 1.50 USD per 1,000 pages for plain text, 10 USD with layout. **Azure Content Understanding** also handles audio, video and free definitions of fields, and adds model tokens to the price. Bad extraction is a common hidden reason for bad answers. Look at the extracted text before you change the prompt.

**Personal data.** Remove what you do not need *before* it is indexed or logged. The two patterns in Task 14.2 show the idea; they do not find names or addresses. Azure Language has PII detection for that, and it also makes mistakes. Test it on your own texts.

**Where data is, and where it is processed.** These are two questions. Stored data stays in the geography you chose. With a **Global** deployment, a prompt may be *processed* in any Azure region; **Data Zone** keeps it inside the EU, the US or Asia Pacific; **Standard** keeps it in the geography ([deployment types](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types), page dated 2026-08-12). This kit uses Global, because it is cheapest and the data is made up.

**The right to be forgotten.** One person asks to be deleted. The list of places is longer than people expect: the database, the search index, logs and traces, old versions of files, deleted files that can still be restored, backups, exported evaluation sets. Put the user ID on every record from the first day. Set an expiry (**TTL**, time to live) so that most data deletes itself.

**Storage settings worth knowing.** Tiers from hot to archive trade price against speed; archive can take up to 15 hours to bring a file back. Soft delete and versions protect against mistakes, cost money, and still hold "deleted" data.

**Microsoft Fabric** is the platform for analysis: one lake for all teams (**OneLake**), with reports and data science on top. Its data agent answers questions about tables with the rights of the user who asks. It needs paid capacity (F2 or larger).

**Not deployed by this kit:** Blob Storage and events for ingestion, Document Intelligence, Fabric, PostgreSQL, Azure SQL. Chat history is challenge C14.1.

## Interview questions

1. A manual was withdrawn three months ago, and the assistant still quotes it. Why, and how do you make sure it never happens again?
2. When is Cosmos DB the right choice, and when is it not?
3. A user asks you to delete all their data. Walk me through it.
4. Would you store vectors in the operational database or in a separate search service?

<details>
<summary>Model answers</summary>

1. The load adds and updates, and nobody handles deletes. I remove the chunks now and check other withdrawn documents the same day, because it is a safety topic. Then I make deletes part of the sync: compare the source with a ledger, delete what is gone, and stop if suspiciously much is gone. A daily check compares both sides and raises an alert, and the golden set gets a question about a withdrawn document.
2. Right: fast reads and writes by key, records with changing fields, many regions, and a clear partition key. Not right: many joins, sums over everything, or a team that knows SQL well and has a few gigabytes of data. I estimate the request units of the five most frequent operations before I decide.
3. I verify the person and find all places: database, index, logs, file versions, backups, evaluation sets. With the user ID on every record, most of it is one query per store. Backups expire by schedule, which the policy must state. I check for legal reasons to keep something, record what was deleted without keeping the content, and answer within the legal time.
4. I start with how often the data changes and how good the ranking must be. If the vectors belong to one record that changes all the time, I keep them together and avoid a second copy. If I search many sources and need keyword, vector and a ranking step, I use a search service and accept the sync work. I test both with the golden set.

</details>

## Exam skills

AI-103 (knowledge and data for AI solutions), AZ-305 (data storage design), DP-420 (Cosmos DB).
