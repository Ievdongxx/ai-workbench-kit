# ai-workbench-kit

A multi-model AI workbench one person can run from a phone: an orchestrator writes the specs, Grok Build implements, Codex reviews. The Grok and Codex seats need no API keys and no per-token billing, since they run on subscriptions you already have. (An optional Gemini seat uses its own CLI and auth; in our setup that's a free-tier key.)

一个人也能跑的多模型 AI 工作台，在手机上指挥就行。Grok 和 Codex 这两个席位不需要 API key，也不按 token 付费，用的就是你已经订好的订阅。可选的 Gemini 席位不在此列，它走自己的 CLI 和鉴权，我们这边用的是免费层 key。

## From the commander's seat / 指挥官视角

I'm not a professional developer. Most of this happens on my phone (couch, bed, wherever): I type something like "build me a tool that does X" into a chat app, the orchestrator turns it into a spec I never have to read in full, the builders build, the reviewer reviews, and back comes a result and, now and then, a decision to make. The subscriptions work the night shift; I just steer.

我不是职业开发者。这套东西大部分时间是我拿着手机指挥的，在聊天框里打一句“给我做个能干 X 的工具”，后面的事交给调度员、施工方和终审。回到我手里的只有结果，偶尔再有几个要我拍板的选择。订阅在替我上夜班，我只管掌舵。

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

It rests on three rules. Every job starts as a written spec (file-by-file requirements, hard constraints, how the result will be checked), so the builder has almost no room to improvise. The builder never reviews its own work: a different model does, read-only, and the orchestrator checks the claims itself by re-running the tests and reading the diff before anything reaches you. And every stall or failure becomes a line in the playbook; two of those are already baked into the scripts below.

## What's inside / 仓库内容

| Path | What it is |
| --- | --- |
| `playbook/` | The playbook, in Chinese: roles, dispatch flow, hard-won pitfalls |
| `templates/` | Copy-paste templates: spec (任务书), review request, handoff note |
| `scripts/dispatch.py` | Sends a spec file to Grok Build, headless, with the flags that actually work |
| `scripts/review.py` | Sends a repo to Codex for a read-only review. stdin has to be closed or it hangs |
| `scripts/dispatch-grok.sh` / `dispatch-codex.sh` / `dispatch-gemini.sh` | Thin bash wrappers for one-off dispatches to all three seats, with the same pitfall fixes baked in (`--always-approve`, `< /dev/null`, Gemini prompt-length guard) |
| `templates/charter-template.md` | A fill-in charter: roles, seats, the five dispatch rules and the cost rule |
| `examples/` | One complete real case, traced end to end. Not a demo |

## Quick start / 快速开始

You need Python 3.10+, the Grok Build CLI (`grok`, logged in) and the Codex CLI (`codex`, logged in). The `gemini-api` CLI, configured with its own key, is optional and only matters for the Gemini dispatch wrapper.

```
# 1. Write a spec (start from templates/spec-template.md), then dispatch it:
python3 scripts/dispatch.py --spec task.md --cwd ./my-project --out run-log.md

# 2. Have a different model review the result, read-only:
python3 scripts/review.py --repo ./my-project --focus "error handling and tests" --out review.md

# Preview either command without running it:
python3 scripts/dispatch.py --spec task.md --cwd ./my-project --dry-run
```

## How this differs / 和同类项目的区别

To be upfront: this is **not** the first tool of its kind, and it isn't the most powerful. If you run a dev team, look at the mature orchestrators: [awslabs/cli-agent-orchestrator](https://github.com/awslabs/cli-agent-orchestrator), topology-loop or mco. They're more general and more engineered than this kit.

This kit is for a different seat: a solo creator, not a dev org. The "team" is you plus AI subscriptions, and it drives the CLIs of the ones you already pay for (Grok, Codex) instead of metered API calls, so there are no API fees. You direct everything from a chat app on your phone; the orchestrator pattern is built around that, not around an IDE.

It isn't only for code. The same dispatch pattern runs X research, drafting, reviews and everyday life and business errands. The playbook, templates and pitfall list are written in Chinese, for Chinese-speaking solo builders. And `examples/` has an actual project (spec → build → tests → review) made with this exact workflow, timestamps and failures included.

## The proof / 实跑案例

[`examples/grok-x-digest-case.md`](https://github.com/Ievdongxx/ai-workbench-kit/blob/master/examples/grok-x-digest-case.md) follows a real open-source CLI, grok-x-digest (the sibling project), from a one-line idea to tested, working software, using nothing but this kit's workflow. A few numbers from that run: the first dispatch failed outright (headless approval stall, zero files written). The retry produced a working version in about a minute. The review loop then failed the code twice, and the test suite grew from 4 tests to 24 before it passed. The failures are left in the trace rather than edited out, and the stall's fix is baked into `scripts/dispatch.py`.

## License

MIT
