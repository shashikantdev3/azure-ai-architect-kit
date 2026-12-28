# Module 00: Setup and cost safety

- **You will build:** Fernhollow Assist on your computer. If you have Azure, also a copy there that you can delete with one command.
- **Time:** about 30 minutes on your computer. The Azure part is optional and takes 90 minutes more.
- **Cost:** nothing on your computer. In Azure under 1 USD, if you delete everything at the end.

## The idea in plain English

A technician stands in front of a turbine and wants to know if today's wind is too strong for climbing. The answer is on page 14 of some manual. Fernhollow Assist finds that page and answers in one sentence, with the name of the manual, so that the technician can check it.

It works in two steps, and you will meet them in every module:

```mermaid
flowchart LR
    q([question]) --> s[1. search the manuals<br/>for the best pieces of text]
    s --> m[2. an AI model writes<br/>an answer from them]
    m --> a([answer + sources])
```

This pattern is called **RAG** (retrieval-augmented generation): first look it up, then write. The model is the expensive part. That is why the kit can replace it with a simple stand-in, the **stub**, which only copies the best sentences. With the stub everything runs on your computer for free.

In Azure the same app costs money, also while nobody uses it. Think of a hire car with a meter that keeps running when you park. So this module teaches how to start, and also how to hand the car back.

## Tasks

### Task 00.1: Start the app

**Cost:** Local | **Time:** 20 min

Did you follow "Start here" on the front page? Then the app is running already. Go to step 3.

1. Install Python 3.12, download the kit and open a terminal in its folder, as described in [Start here](../../README.md#start-here).
2. Type `python scripts/start.py`. The first time takes a few minutes. Then your browser opens the chat page.
3. Click the three suggested questions, one after the other. Look at the small lines under each answer.
4. Now ask something that no turbine manual knows: `Give me a pizza recipe`.
5. Ask the same thing in two ways, and compare the answers: `What is the wind limit for climbing?` and `At what wind speed must I stop climbing?`
6. Stop the app: go back to the terminal and press Ctrl+C.

**Check it worked:** each of the three answers names at least one manual. For the pizza, the app says that it does not know. That is what you want when there is no source.

In step 5 the first answer is about the motor that turns the turbine into the wind. It has a source, and it is still the wrong answer: the search found the wrong page, and the stand-in copied from it. The second question finds the limit, 15 m/s. So a source tells you where a sentence comes from, and you still have to read whether it answers your question. Better search is the topic of modules 03 to 05.

### Task 00.2: Come back tomorrow

**Cost:** Local | **Time:** 10 min

All other modules begin with these two steps, so do them once now.

1. Open a terminal in the kit's folder, as you did the first time.
2. Switch on the kit's own Python environment:

   ```powershell
   .venv\Scripts\activate
   ```

   The line now begins with `(.venv)`. On a Mac or Linux, type `source .venv/bin/activate`.

   **"Running scripts is disabled on this system"?** Many Windows computers say this the first time. Type the next line once, answer `Y`, and try again. It allows scripts on your own computer, for your user only. Does your organisation manage this computer? Then ask first, or take the [other way](../../docs/troubleshooting.md#on-your-computer).

   ```powershell
   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
   ```

3. Try it with a look ahead to module 06:

   ```powershell
   python scripts/run_agent.py "Is T-03 running?"
   ```

**Check it worked:** you see one step, and in the text below it `id: T-03` and `status: running`. T-03 is one of Fernhollow's turbines.

This is a second program, the **agent**. The chat page only reads manuals. The agent also looks up turbines and spare parts. It has no page of its own, so from module 06 on you work in the terminal. The stand-in lists what it found, as raw data; a real model would write sentences.

### Open, search and undo

You need this from module 01 on. Do you have an editor such as VS Code? Then you know all three.

| You want to | Do this in Windows |
|---|---|
| Look into a file | In Explorer, click it with the right button, then **Open with**, then **Notepad**. Do not double-click a file that ends with `.py`: Windows may run it |
| Find a word in the files of a folder | In the terminal: `Select-String -Path infra\modules\* -Pattern disableLocalAuth`. Put your own folder and word there. On a Mac or Linux: `grep -rn disableLocalAuth infra/modules` |
| Undo a change in a file | Leave the file open after you save it. Then press Ctrl+Z until the old text is back, and save again. With Git, `git restore` and the name of the file does the same |

### Task 00.3: Know the price before you spend

**Cost:** Local | **Time:** 5 min

If you put the app into your own Azure subscription (the setup `payg`), you pay for two things:

| What | Price, checked on 3 December 2026 |
|---|---|
| The place that stores the app (Container Registry) | about 5 USD a month, whether anybody uses the app or not |
| Questions to the AI model | about 0.22 USD for 100 questions |

1. You deploy the app, ask 100 questions, and forget it for a month. What do you pay?
2. The setup `secure`, with a private network, costs about 120 USD a month. You finish your test on Friday at five. What do you do?

<details>
<summary>Answers</summary>

1. About 5.22 USD.
2. Delete it before you go home. One command does that, and one command brings it back on Monday. The kit also creates a budget alert, but an alert only warns you. It does not stop the spending.

</details>

**Check it worked:** you can say why deleting is a better habit than watching the bill. All prices: [costs](../../docs/costs.md).

## Do you have Azure?

If you do, continue with [the same app in Azure](in-azure.md) (tasks 00.4 to 00.7). It works with a free account, with your own subscription, and with resources that you already have.

If you do not, go on without it. The main tasks of the modules need no Azure.

## Common mistakes

- **Typing `python` in the wrong folder.** The terminal shows its folder at the start of the line. It must be the one with `README.md` in it.
- **Forgetting `.venv\Scripts\activate`** in a new terminal. Then the scripts say that Python cannot find the kit's packages.
- **Reading the stub's answers as AI.** The stand-in copies sentences, sometimes the wrong ones. A real model writes its own sentences. In module 01 you can compare the two.

## Next

- **You know some Python:** go to [module 06](../06-tools-and-agents/README.md) and build an agent. It needs nothing from modules 01 to 05. [All ways through the kit](../README.md#choose-your-way).
- **You do not write code:** take the [route without code](../without-code.md): five stops, about two hours.

For a second visit: the [architect page](architect-depth.md) of this module.
