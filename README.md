# Azure AI Architect Kit

Learn to build an AI assistant for Azure, test it, and explain your design, in small steps. You start on your own computer. You need no Azure account, no money and no experience with AI.

Experienced developers and architects have [a section of their own](#for-experienced-developers-and-architects). If you lead a team and do not write code, do "Start here" below, then take the [route without code](modules/without-code.md) (about two hours). If you may not install anything, just read it: it shows what the screen says.

[![CI](https://github.com/shashikantdev3/azure-ai-architect-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/shashikantdev3/azure-ai-architect-kit/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

![The chat page of Fernhollow Assist. Somebody asked what to do when lightning is detected nearby. The answer says to move at least 300 metres away, and names the manual it comes from.](docs/images/fernhollow-assist.png)

*The app of this kit on a laptop, without Azure. It answers from the manuals of Fernhollow, a wind turbine company that we made up, and it shows where each answer comes from. A simple stand-in writes the answers here, not a real AI model.*

## Start here

About 15 minutes, most of it waiting. You do not write code.

1. **Install Python 3.12.** With a newer version the kit stops and tells you so, because it is tested with 3.12 only. You can have both. [Download it from python.org](https://www.python.org/downloads/release/python-31210/). On Windows take "Windows installer (64-bit)" and tick **Add python.exe to PATH** in its first window. If your organisation manages this computer, ask first whether you may install it.
2. **Get the kit.** At the top of this page click the green **Code** button, then **Download ZIP**. Right-click the file and choose **Extract All**. If you use Git, clone it instead: some later tasks undo your changes with `git restore`.
3. **Open a terminal in the kit's folder.** That is the folder in which you see `README.md`. On Windows 11, right-click an empty spot there and choose **Open in Terminal**.
4. **Type this and press Enter:**

   ```powershell
   python scripts/start.py
   ```

   On a Mac or Linux, type `python3` instead of `python`.

It installs what the kit needs into a folder of its own (about 200 MB). Then your browser opens the page from the picture. Click one of the three questions.

The word `stub` at the top right means that a simple stand-in plays the AI model. It is free and needs no internet. It copies sentences from the manuals, and sometimes it picks the wrong ones. So this first run shows how the app works, not how good a real model is.

<details>
<summary>You see something else?</summary>

| You see | Do this |
|---|---|
| `python` is not recognized, or the Microsoft Store opens | Close the terminal and open a new one. Still there? Run the Python installer again and tick **Add python.exe to PATH** |
| `can't open file` | The terminal is in another folder. Go back to step 3. After **Extract All**, the right folder is often inside a second one with the same name |
| Anything else | [Troubleshooting](docs/troubleshooting.md#on-your-computer) |

</details>

**Next:** [module 00](modules/00-setup-and-cost-safety/README.md) explains what you just started. After it, choose your way: [with some Python](modules/README.md#choose-your-way) or [without code](modules/without-code.md).

## What you learn

| Modules | Topic | Afterwards you can |
|---|---|---|
| 00 to 05 | Answers from your own documents: first search, then write. This pattern is called RAG (retrieval-augmented generation) | build an assistant that names its sources, and measure how good its answers are |
| 06 to 08 | Agents: an AI that looks things up and acts | give an AI tools, set limits, and let a person approve the risky step |
| 09 and 10 | Safety, and a look inside | attack your own app, and find out why an answer was slow or wrong |
| 11 to 16, in work | AI for a whole organisation | plan security, cost, releases and data for many teams |

**[See all modules](modules/README.md)** with their times and costs. Nobody needs all of them. A module takes 2 to 5 hours, and the top of its page names the two tasks to do if you have less time.

## Good to know

- **You do not need Azure.** The main tasks run on your computer. If you have a subscription, you can also run the app there: about 5 USD a month while it exists, and about 0.22 USD for 100 questions. [All costs](docs/costs.md).
- **Nobody has deployed this kit to a real subscription yet, and nobody has tried it with a real AI model.** Both are written, but not tested. What is tested on every change: the app with its stand-in, and the solutions of the tasks. So every score in the kit comes from the stand-in, and every Azure price is an estimate. [More about that](docs/verification.md).

## For experienced developers and architects

Quick start: Python 3.12, clone, `python scripts/start.py`.

- [Architecture](docs/architecture/README.md): how the app works in Azure, with the decisions behind it, a threat model and a cost model. It is a Python app (FastAPI) on Azure Container Apps, with Microsoft Foundry for the models, Azure AI Search, and Bicep for the infrastructure. The parts sign in to each other without stored keys or passwords.
- [Deploy it](docs/deployment-guide.md) with `azd up`: on a free account, your own subscription, or resources you already have. The same app also exists [in C#](src/dotnet/README.md), so far only for your own computer.
- [Challenges](docs/challenges.md): features you build yourself and send as a pull request, from small to large. [How to contribute](CONTRIBUTING.md).

Unknown word? [Glossary](docs/glossary.md). Microsoft changed a name? [Old and new names](docs/service-names.md). There is also a sister kit for low-code agents: [copilot-studio-architect-kit](https://github.com/shashikantdev3/copilot-studio-architect-kit).

---

Fernhollow Wind Services does not exist, and all its data is made up. This is training material: AI answers can be wrong, and prices change (checked on 3 December 2026). Community project, not affiliated with or endorsed by Microsoft. [MIT licence](LICENSE), [intended use](TRANSPARENCY_FAQ.md), [report a problem](SECURITY.md).
