# ai-workbench-kit

**A one-person, multi-model AI workbench: you command from your phone, an orchestrator writes the specs, Grok Build implements, Codex reviews.**

**一个人也能跑的多模型 AI 工作台：你在手机上指挥，调度员写任务书，Grok Build 写代码，Codex 做终审。**

No API keys, no per-token bills for the Grok and Codex seats — they run on the subscriptions you already have. (An optional Gemini seat uses its own CLI and its own auth; in our setup that is a free-tier key.)

不需要 API key、不按 token 付费 — 指的是 Grok 与 Codex 两个席位，它们都跑在你已经订好的订阅上。（可选的 Gemini 席位用它自己的 CLI 和鉴权；我们的用法是免费层 key。）

## From the commander's seat / 指挥官视角

I am not a professional developer. Most of this runs while I am on my phone — on the couch, in bed, wherever — typing things like "build me a tool that does X" into a chat app. The orchestrator turns that into a spec I never have to read in full, the builders build, the reviewer reviews, and what comes back to me is a result and, occasionally, a decision to make. My subscriptions work the night shift. I just steer.

我不是职业开发者。这套东西大部分时间是我拿着手机指挥的 — 沙发上、床上，在聊天框里打一句"给我做个能干 X 的工具"，调度员把它变成我不需要细看的任务书，施工的施工、审查的审查，最后回到我手里的只有结果，和偶尔几个要我拍板的选择。订阅在替我上夜班，我只负责掌舵。

## How it works / 怎么运转

```
You （指挥官， phone / 手机）
  │  plain-language requests, final decisions
  ▼
Orchestrator （调度员， a chat AI)
  │  writes a written spec （任务书） for every job
  ├──────────────► Grok Build (builder / 施工方）
  │                  headless: grok --always-approve -p "<spec>"
  ├──────────────► Codex (reviewer / 终审）
  │                  headless: codex exec --sandbox read-only < /dev/null
  ▼
Verified result back to your phone
```

Three rules make it work:

1. **Every job starts as a written spec.** File-by-file requirements, hard constraints, and how the result will be checked. The builder has almost no room to improvise — and no excuse to.
2. **The builder never grades its own homework.** A different model reviews, read-only, and the orchestrator verifies the claims (re-runs the tests, reads the diff) before anything reaches you.
3. **Lessons get written down.** Every stall or failure becomes a line in the playbook — two of them are already baked into the scripts below.

## What's inside / 仓库内容

| Path | What it is |
|---|---|
| `playbook/` | The Chinese playbook: roles, dispatch flow, and the hard-won pitfall list |
| `templates/` | Copy-paste templates: spec （任务书）, review request, handoff note |
| `scripts/dispatch.py` | Send a spec file to Grok Build, headless, with the flags that actually work |
| `scripts/review.py` | Send a repo to Codex for a read-only review (stdin closed, or it hangs) |
| `scripts/dispatch-grok.sh` / `dispatch-codex.sh` / `dispatch-gemini.sh` | Thin bash wrappers for one-off dispatches to all three seats, with the same pitfalls baked in (`--always-approve`, `< /dev/null`, Gemini prompt-length guard) |
| `templates/charter-template.md` | A fill-in charter: roles, seats, the five dispatch rules, and the cost rule |
| `examples/` | A complete real case, traced end to end — not a demo |

## Quick start / 快速开始

Requirements: Python 3.10+, the Grok Build CLI (`grok`, logged in), the Codex CLI (`codex`, logged in). Optional: the `gemini-api` CLI (configured with its own key) for the Gemini dispatch wrapper.

```bash
# 1. Write a spec (start from templates/spec-template.md), then dispatch it:
python3 scripts/dispatch.py --spec task.md --cwd ./my-project --out run-log.md

# 2. Have a different model review the result, read-only:
python3 scripts/review.py --repo ./my-project --focus "error handling and tests" --out review.md

# Preview either command without running it:
python3 scripts/dispatch.py --spec task.md --cwd ./my-project --dry-run
```

## How this differs / 和同类项目的区别

Honest version first: this is **not** the first tool of its kind, and not the most powerful. If you run a dev team, look at the mature orchestrators — [awslabs/cli-agent-orchestrator](https://github.com/awslabs/cli-agent-orchestrator), topology-loop, or mco. They are more general and more engineered than this kit.

This kit exists for a different seat: **one person, not a team.** Its differences are the point:

- **Built for a solo creator**, not a dev org — the "team" is you plus AI subscriptions.
- **Zero API fees** — it drives the CLIs of subscriptions you already pay for (Grok, Codex), instead of metered API calls.
- **Phone-first command** — you direct everything from a chat app on your phone; the orchestrator pattern is designed for that, not for an IDE.
- **More than code** — the same dispatch pattern runs X research, drafting, reviews, and everyday life/business errands, not just software tasks.
- **A Chinese playbook** — the workflow, templates, and pitfall list are written for Chinese-speaking solo builders.
- **A real case, fully traced** — `examples/` contains an actual project (spec → build → tests → review) produced with this exact workflow, timestamps and failures included.

## The proof / 实跑案例

[`examples/grok-x-digest-case.md`](examples/grok-x-digest-case.md) traces a real open-source CLI — **grok-x-digest**, a sibling open-source project — from a one-line idea to tested, working software, using nothing but this kit's workflow. Some numbers from that run: the first dispatch failed outright (headless approval stall — zero files written), the retry produced a working version in about a minute, and the review loop then failed the code twice and grew its test suite from 4 to 24 tests before passing it. The failures are in the trace, not edited out, and the stall's fix is baked into `scripts/dispatch.py`.

## License

MIT
