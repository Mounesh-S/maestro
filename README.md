# Maestro

**A command-line tool where Claude, Codex and Gemini work together like a small engineering team: one writes the code, one reviews it, and one fixes what the review finds.**

An AI agent that writes code and then checks its own work tends to miss its own mistakes. Real teams split that work between people. Maestro does the same with AI coding agents, and it runs on the subscription accounts developers already have for these CLIs, so it needs no API keys.

## How it works

```
you type a task in `jam`
        │
        ▼
  ┌─────────────┐   clear task?  ──► rule-based routing (no AI call)
  │   router    │
  └─────────────┘   unclear?     ──► one small AI call decides
        │
        ├── question / research / design / review ──► one agent answers directly
        │
        └── code change ──► implement ──► review ──► fix ──► done
                            (Claude)      (Claude,    (Codex)
                                           2nd account)
```

- **Routing without wasted tokens.** Asking an AI which agent should take a task costs a full model call, even when the answer is obvious. Maestro first checks simple rules (for example, "explain…" goes to the fast answerer, "fix…" goes to the code pipeline) and only calls a model when the task is genuinely ambiguous.
- **Implement → review → fix pipeline.** Code changes go through 3 stages. Each stage gets only the short output of the previous stage, not the whole history, and every step writes its result to `<repo>/.ai/` so you can read exactly what happened.
- **Role profiles.** `profiles/` holds the developer, reviewer, fixer and researcher roles, plus a shared `CODING_STANDARDS.md` that every agent follows.
- **Subscription accounts, no API keys.** Agents run through the official CLIs (Claude Code, Codex CLI, Antigravity/Gemini CLI) logged in with normal subscription accounts. A second account can be assigned to a role (for example, the reviewer), and Maestro falls back to the default account if that one is not logged in yet.
- **Local models too.** Any agent CLI the orchestrator supports can be added as a profile. Through its OpenCode provider, Maestro can also run on local models (for example through Ollama), with no paid API at all.
- **Shared project memory.** All three CLIs read the same project notes through `CLAUDE.md`, `AGENTS.md` and `GEMINI.md` links to one shared file, and answers are logged to a shared history, so switching agents does not lose context.

## Commands

Run `jam` inside a repository, then type a task, or use:

| Command | What it does |
|---|---|
| `/help` | Show all commands |
| `/status` | Show how the last task was routed |
| `/router <provider> <model>` | Change the model used for unclear routing decisions |
| `/implementer`, `/reviewer`, `/fixer <profile>` | Swap the profile for a pipeline stage |
| `/logs` | List this project's `.ai/` run records |
| `/clear` | Clear the session history |

## Setup

Requirements: Python 3.12, tmux, and the Claude Code, Codex and Antigravity/Gemini CLIs installed and logged in.

1. Install the orchestration layer (see **Built on** below) and start its server.
2. Install the profiles: copy `profiles/*.md` into the orchestrator's profile directory.
3. Install the workflow: copy `workflows/maestro_task.py` into its workflow directory.
4. Optional second account: copy `accounts.example.json`, point it at the second account's config folder, and log in once.
5. Put `bin/jam` on your `PATH` and run `jam` in any repository.

## Built on

Maestro runs on top of [CLI Agent Orchestrator](https://github.com/awslabs/cli-agent-orchestrator) by AWS Labs (Apache-2.0), which manages the agent sessions in tmux. I use [a customized copy of it](https://github.com/Mounesh-S/cao/tree/myai-customizations) with one added feature: a per-profile `account` field so different roles can run on different subscription accounts. Everything in this repository (the `jam` CLI, the router, the pipeline workflow, the profiles and the shared-context layer) is my own work.

## Status

Personal project, built in late August and early September 2026.
