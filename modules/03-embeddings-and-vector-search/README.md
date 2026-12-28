# Module 03: Embeddings and vector search

- **You will build:** a search by meaning, joined with a search by words, and a table that shows which one finds more.
- **Time:** about 2 hours. Little time? Do tasks 03.1 and 03.3 (30 minutes, no code).
- **Cost:** nothing.
- **Before you start:** open a terminal in the kit's folder and type `.venv\Scripts\activate` ([how](../00-setup-and-cost-safety/README.md#task-002-come-back-tomorrow)). Unknown word? [Glossary](../../docs/glossary.md#finding-answers-modules-01-to-05).

## The idea in plain English

A technician asks: "The machine head does not follow the wind." The manual says "yaw misalignment". Same thing, other words. How can a search find it?

There are two ways to search:

- **Keyword search** looks for the same words. It is very good with codes such as `Y-310`. It is helpless when somebody uses other words. The usual formula is called **BM25**: rare words count more, and long texts get no advantage.
- **Vector search** looks for the same meaning. A special model turns every text into a list of numbers, an **embedding**. Think of it as a place on a map: texts with a similar meaning get places near each other. **Cosine similarity** says how near: 1 is the same direction, 0 means no relation.

Each one finds things that the other one misses. So you use both and join the two lists. That is **hybrid search**. In Azure, Fernhollow Assist does this. The app on your computer is simpler: it only compares vectors. You will see what that costs.

## What changes in Fernhollow Assist

You rebuild parts of its search by hand. The app itself stays as it is.

```mermaid
flowchart LR
    q([question]) --> v[vector search<br/>same meaning]
    q --> k[keyword search<br/>same words]
    v --> h[join the lists]
    k --> h
    h --> t[the best 4 pieces<br/>of the manuals]
```

The manuals are cut into 47 pieces, called **chunks**. Module 04 shows how.

## Tasks

### Task 03.1: See embeddings work (and fail)

**Cost:** Local | **Time:** 15 min

1. Compare five sentences with each other:

   ```bash
   python modules/03-embeddings-and-vector-search/starter/try_search.py similar
   ```

   At the top, the script says that your functions are not written yet. Until then it uses the reference answer. **Dimensions** are the numbers in one list.
2. Look at the row `[0]`. "Lock the rotor" and "insert the locking pin" mean nearly the same. How near does the table say they are?
3. The other sentences have 0.00. Is a gearbox really as far from a rotor as the canteen?

<details>
<summary>What is going on?</summary>

Only 0.27, and that is wrong: to a person these two sentences are close. This is the **stub**, the simple stand-in for a model. It does not know any meaning. It only counts words that are the same, such as "rotor". A real embedding model has read millions of texts and puts "lock the rotor" near "locking pin". You can try one in the [second part](real-model.md).

</details>

**Check it worked:** you see a table with 1.00 from corner to corner and 0.27 for the first two sentences.

### Task 03.2: Write the search

**Cost:** Local | **Time:** 45 min

Open `modules/03-embeddings-and-vector-search/starter/vector_search_starter.py`. The reference answer is `solution.py`; try first. Run the tests after each part. The tests of the other parts then show up as "deselected".

**A. Near or far.** Write three functions. The first lines of the file already import `math`.

- `cosine`: multiply the two lists number by number, and add up the results. Divide this by the length of the first list times the length of the second. The **length** of `[3, 4]` is `math.sqrt(3*3 + 4*4)`, so 5. An example: `[1, 0]` and `[1, 1]` give 1 / (1 × 1.41) = 0.71.
- `normalize`: divide each number by the length of the list.
- `exact_top_k`: give every item its points, sort, and return the best names. This is how you sort pairs from high to low, and by name when the points are equal:

  ```python
  pairs = [("b", 0.2), ("a", 0.9)]
  sorted(pairs, key=lambda pair: (-pair[1], pair[0]))  # [("a", 0.9), ("b", 0.2)]
  ```

```bash
pytest modules/03-embeddings-and-vector-search/starter -x -k "cosine or normalize or exact"
```

**B. Join two lists.** Write `rrf`. Every list gives a piece `1 / (60 + position)` points; the first position is 1. Add the points of all lists. A piece that is high in both lists gets the most.

```bash
pytest modules/03-embeddings-and-vector-search/starter -x -k "rrf"
```

**Check it worked:** the two commands say `4 passed` and `2 passed`. If a script later says that `bm25_scores`, `rank` and two others are not written yet, that is fine: they are extra.

<details>
<summary>Extra, if you like formulas: the search by words</summary>

Write `bm25_scores` and `rank`. The formula is in the file. In words: `tf` is how often the word is in the text, `idf` is how rare the word is in all texts, and `ln` is `math.log`. `k1` says how soon a repeated word stops counting more. `b` says how much a long text loses.

```bash
pytest modules/03-embeddings-and-vector-search/starter -x -k "bm25"
```

`recall_at_k` and `vector_index_bytes` are extra too. They belong to the [architect page](architect-depth.md).

</details>

### Task 03.3: One question, three lists

**Cost:** Local | **Time:** 15 min

1. In module 00 you asked the app: "What is the wind limit for climbing?" The answer was about a motor. Now you can see why:

   ```bash
   python modules/03-embeddings-and-vector-search/starter/try_search.py search --question "What is the wind limit for climbing?"
   ```

   You see three lists with four pieces each. The right piece is called "Wind speed limits". Where is it in each list?
2. The app writes its answer mostly from the first piece. On your computer it uses only the **vector** list. So what went wrong in module 00?
3. Now ask in words that the manual does not use. The right piece is "Y-101 Yaw misalignment":

   ```bash
   python modules/03-embeddings-and-vector-search/starter/try_search.py search --question "the machine head will not follow the wind"
   ```

<details>
<summary>Compare</summary>

- **The wind limit:** fourth in the vector list, first in the keyword list, first in the joined list. The page was found, but in fourth place, and the stand-in wrote from the first one. With hybrid search the right page comes first.
- **Other words:** third, fourth, third. All lists put "Wind speed limits" first, because the word "wind" is in it. Keyword search cannot do better. A vector search with a real model should. The stub cannot show you that.

</details>

**Check it worked:** for the wind limit, the right piece is in place 4, 1 and 1. For the other words, it is in place 3, 4 and 3.

### Task 03.4: All questions at once

**Cost:** Local | **Time:** 15 min

1. Now not one question, but many. Take the 31 test questions that have an answer in the manuals:

   ```bash
   python modules/03-embeddings-and-vector-search/starter/try_search.py compare
   ```

   ```text
   | Mode | Hit rate | MRR |
   |---|---|---|
   | vector | 0.935 | 0.903 |
   | keyword | 1.000 | 0.984 |
   | hybrid | 1.000 | 0.944 |
   ```

   Below the table, the script names the questions in which one list beats another.

   **Hit rate:** how often the right document is in the first four. **MRR:** how high up it is; 1 means always first.

   In module 01 the app had 0.871, not 0.935. It throws away pieces with few points, and this script does not. [Module 05](../05-advanced-rag/README.md) looks at that limit.
2. Keyword search alone is even a little better than both together. Would you switch the vector search off?

<details>
<summary>One answer</summary>

Not because of this table. The stub's vectors know no meaning, so they had no chance. And whoever wrote the test questions had the manuals in front of them, so the questions use the same words. Real technicians will not. Test with a real embedding model and with real questions before you decide.

</details>

**Check it worked:** your table is the same.

## Check yourself

1. Somebody types a part number. Which search do you trust?
2. You change the embedding model. What happens to the 47 pieces that are already stored?
3. Why does hybrid search use positions (first, second, third) and not the points of each search?

<details>
<summary>Answers</summary>

1. Keyword search.
2. Every piece must be turned into numbers again. Numbers from two models do not fit together, like two maps with a different scale.
3. The two searches count in different units. A position means the same in both.

</details>

## Common mistakes

- **Only vector search, although people type codes and part numbers.** Use both.
- **Two embedding models in one index.** There is no error. The results are just bad.
- **Copying a minimum score from one kind of search to another.** Each one has its own scale.

## Clean up

Nothing to clean up.

## Next

- **Go on:** in [module 04](../04-rag-pipeline/README.md) you follow one question the whole way, from the manual to the answer. If you come from there, go to [module 05](../05-advanced-rag/README.md).
- **With Azure or a real model:** [see vectors that know meaning](real-model.md).
- **For your second visit:** the [architect page](architect-depth.md), about size, price and filters. It also has an optional task, 03.5.
- **More to build:** the [challenges](CHALLENGES.md) of this module.
