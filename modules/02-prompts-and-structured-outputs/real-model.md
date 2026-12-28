# Module 02, second part: a real model fills in the form

Optional. Do the tasks on your computer first: [module 02](README.md).

**Nobody has run these steps yet.** They are written from Microsoft's documentation. If something does not work, [tell us](https://github.com/shashikantdev3/azure-ai-architect-kit/issues).

Tasks 02.4 and 02.6 cost nothing. Task 02.5 costs a few cents in Azure.

## The tasks

### Task 02.4: A small model on your computer

**Cost:** Local | **Time:** 40 min

1. Start Docker Desktop, then type `docker compose up -d`. The first start downloads about 3 GB, and you need about 8 GB of free memory.
2. Ask one question with the form:

   ```bash
   python modules/02-prompts-and-structured-outputs/starter/try_structured.py --mode local
   ```

3. Ask again with `--no-schema` at the end. Now the model only reads "reply with JSON" in the prompt, and gets no form.
4. Ask something that the documents do not cover: `--question "Which wine goes with fish?"`.

**Check it worked:** you can say how often `parsed` was `true`, with the form and without it.

### Task 02.5: Strict mode in Azure

**Cost:** Pay-as-you-go | **Time:** 30 min

In Azure the service itself makes sure that the reply fits the form. Microsoft's page from 24 August 2026 does not name gpt-5.4-mini, the model of this kit, so we do not know yet whether it works. You can find out.

1. Set up the kit in Azure with the profile `payg` ([module 00](../00-setup-and-cost-safety/README.md)).
2. Run the command from task 02.4 with `--mode payg` and three questions: one about a procedure, one about a fault code, one that the documents do not cover.
3. An error 400 that names `response_format` means: this model does not support it. Write the message down.
4. Tear down: `azd down --force --purge`.

**Check it worked:** you have one sentence, "strict mode works" or "does not work", with the date and the model. We would like to have it: open a pull request for the [verification log](../../docs/maintainers/verification-log.md).

### Task 02.6: Take a rule away

**Cost:** Local | **Time:** 45 min

The stub does not read the system prompt, so this needs the model from task 02.4.

1. Run the test: `python scripts/run_eval.py --profile local --label with-rule`.
2. In `src/fernhollow/rag.py`, delete rule 3, the sentence for "I don't know". Run the test again with `--label without-rule`.
3. Compare `refusal_accuracy` in the two files, and read the answers to `x01` to `x06`.
4. Put the rule back: `git restore src/fernhollow/rag.py`.

**Check it worked:** you can show with two files what one sentence in the prompt does.

## Clean up

`docker compose down` if you used Docker. `azd down --force --purge` if you used Azure.
