# Module 14: Data for AI

- **You will build:** a search index that stays the same as its documents, also when a document is changed or deleted.
- **Time:** about 2 hours. Little time? Do tasks 14.1 and 14.3 (45 minutes, no code).
- **Cost:** nothing.
- **Before you start:** open a terminal in the kit's folder and type `.venv\Scripts\activate` ([how](../00-setup-and-cost-safety/README.md#task-002-come-back-tomorrow)). Unknown word? [Glossary](../../docs/glossary.md#security-cost-releases-and-data-modules-11-to-16).

## The idea in plain English

A library has shelves and a catalogue. Readers look in the catalogue first. Suppose a safety book is replaced by a new edition and nobody updates the catalogue: readers keep finding the old rule. Nothing looks broken, and the answer is wrong.

In an AI app, the documents are the shelves and the search index is the catalogue. **An index is a copy, and every copy gets old.** So for each kind of data you need answers to four questions:

1. Where is the original, and who may change it?
2. How do new, changed **and deleted** items reach the copy, and how fast?
3. Who may see it?
4. When must it be deleted, and from how many places?

## What changes in Fernhollow Assist

So far the app loads all documents every time, and it never deletes one. New is a script that does only what is needed. It keeps a list of what is in the index, the **ledger**: one fingerprint for each document.

```mermaid
flowchart LR
    s[(Documents<br/>the original)] --> c{compare with<br/>the ledger}
    c -->|new or changed| e[split and embed] --> i[(Search index<br/>the copy)]
    c -->|deleted, or old chunks| d[delete] --> i
    c -->|unchanged| n([no work, no cost])
    e --> l[(Ledger)]
    d --> l
```

## Tasks

### Task 14.1: Watch a copy stay correct

**Cost:** Local | **Time:** 15 min

1. Follow one extra document through its life, a note about crane hire:

   ```bash
   python scripts/sync_documents.py --demo
   ```

   You see four steps. The last line of each step says where the answer to "Who approves crane hire?" comes from.
2. Step 2: nothing changed. How many pieces did the script turn into numbers again? You pay for each of them.
3. Step 3: the note became shorter. Why must a piece be deleted, although the note still exists?

<details>
<summary>Answers</summary>

- None. `embedded 0 chunks`. On a normal day the update costs nothing.
- The note had two pieces, and now it has one. The second piece is still in the index and holds a rule that nobody approved any more. The search would find it and use it.

</details>

**Check it worked:** the last line says `no source`, and the index holds 47 pieces, two fewer than after step 1.

### Task 14.2: Four small functions

**Cost:** Local | **Time:** 60 min

Open `modules/14-data-for-ai/starter/data_starter.py`. The reference answer is `solution.py`; try first. Run the tests after each part. The tests of the other parts then show up as "deselected".

**A. What is to do?** Write `plan`: which documents are new, changed or deleted?

```bash
pytest modules/14-data-for-ai/starter -x -k "plan"
```

**B. Hide personal data.** Write `redact`: no email addresses and no phone numbers in the index. You need a search pattern. `re.sub(pattern, "[email]", text)` replaces everything that fits the pattern:

- For an email address: `r"[\w.+-]+@[\w-]+(\.[\w-]+)+"`. In words: letters, an `@`, letters, then a dot and more letters.
- For a phone number you build it yourself. `\+` is a plus sign, `\d` is one digit, `[ -]?` is one space or hyphen or nothing, and `(...){7,14}` means "this, 7 to 14 times". A number has 8 to 15 digits, and the first one follows the plus sign directly. So write the plus sign, one digit, and then the group. In the group, put the space *before* the digit. Otherwise your pattern also takes the space after the number.

```bash
pytest modules/14-data-for-ai/starter -x -k "personal"
```

**C. Is the load even?** A large database puts its records into boxes, by one field, the **partition key**. If half of all records go into one box, that box gets slow. Write `biggest_share`.

```bash
pytest modules/14-data-for-ai/starter -x -k "uneven"
```

**D. What is too old?** Write `expired`.

```bash
pytest modules/14-data-for-ai/starter -x -k "old"
```

**Check it worked:** all four pass, together 9 tests.

### Task 14.3: Where does it live?

**Cost:** Local | **Time:** 30 min

Six homes for data:

| Home | Good at |
|---|---|
| **Blob Storage** | Files of any size, cheap |
| **Azure AI Search** | Finding texts by words and by meaning |
| **Azure Cosmos DB** | Reading one record by its ID, very fast |
| **Azure SQL Database** | Tables that belong together, and sums that must be right |
| **Microsoft Fabric** | Large reports over years of data |
| **Git** | Text that needs review and history |

Fernhollow has six kinds of data. Give each one a home, with one reason.

1. 40,000 PDF manuals and photos.
2. Passages that the assistant must find by meaning and by exact fault code.
3. The current state of each turbine, read by ID a hundred times per second.
4. Work orders, with parts, prices and hours that must add up.
5. Five years of sensor data for monthly reports.
6. The prompt and the golden set.

<details>
<summary>One good answer</summary>

1. **Blob Storage:** cheap, for files of any size. It is the original.
2. **Azure AI Search:** keyword, vector and ranking in one query. It is a copy of number 1.
3. **Azure Cosmos DB:** very fast reads by ID, and the records can have different fields.
4. **Azure SQL Database:** relations and transactions (several changes that happen together or not at all); a wrong sum is not acceptable.
5. **Microsoft Fabric:** made for large analysis, not for one fast answer.
6. **Git:** they change the behaviour of the app, so they need review and history (module 13).

Other choices can be right too. If work orders already live in PostgreSQL, keep them there. One database less to run is a good reason.

</details>

**Check it worked:** for each choice you can say what would make you change your mind.

## Check yourself

1. A safety rule is withdrawn, and somebody deletes the document. The app still quotes it. Why?
2. One person asks you to delete their data. You delete them from the database. Where else can they be?
3. Somebody corrects a typing mistake directly in the index. What happens at the next update?

<details>
<summary>Answers</summary>

1. The index is a copy. Nobody deleted the pieces there.
2. In the index, in logs, in old versions of files, in backups, and in lists of test questions.
3. The mistake can come back. The index is made from the document, so correct the document.

</details>

## Common mistakes

- **Thinking only of new and changed documents.** The deleted ones do the harm.
- **A new database for every need.** Each one needs a backup, rules and a person.
- **"We store everything in Europe"**, while the model processes the questions somewhere else.

## Clean up

Nothing to clean up.

## Next

- **Go on:** [module 15](../15-architecture-practice/README.md) puts all parts together and asks what happens when one of them breaks.
- **With Azure or a real model:** [see what one read costs in a real database](in-azure.md), a free lab.
- **For your second visit:** the [architect page](architect-depth.md), about partition keys, PDFs, personal data and places.
- **More to build:** the [challenges](CHALLENGES.md) of this module.
