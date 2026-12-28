# What is tested, and what is not

| Part | How it is tested | Result |
|---|---|---|
| The app with the stub, the simple stand-in for an AI model | Automatic tests on every change, in Python and in C# | Works |
| The tasks in the modules | The solution of each coding task is tested on every change. The commands that need no Azure were run by hand | Work |
| Links, Bicep files, container images | Checked or built automatically | No errors. That does not prove that Azure accepts them |
| A small real model on your computer (Docker) | Only the settings file is checked | **Not tried yet** |
| Everything in Azure | Only the files are checked | **Not tried yet.** Nobody has run `azd up` with this kit on a real subscription |
| How good the answers of a real model are | Nothing | **Not measured yet.** All scores in this kit come from the stub. They say nothing about a real model |

## What this means for you

- **On your computer, with the stub:** go ahead.
- **In Azure:** expect that something does not work the first time. Take an hour in which that is fine, and delete everything afterwards with `azd down --force --purge`. These are the places [where it will most likely fail](maintainers/verification-log.md#5-where-it-will-most-likely-fail).
- **You tried it?** Tell us [in an issue](https://github.com/shashikantdev3/azure-ai-architect-kit/issues), also when it worked. Your result goes into the log.

## The details

The [verification log](maintainers/verification-log.md) has every check with its date, every claim that still waits for a real test, and the steps of the deployment test.
