# ai-workbench-kit

A multi-model AI workbench one person can run from a phone: an orchestrator writes the specs, Grok Build implements, Codex reviews. The Grok and Codex seats need no API keys and no per-token billing, since they run on subscriptions you already have. (An optional Gemini seat uses its own CLI and auth; in our setup that's a free-tier key.)

一个人也能跑的多模型 AI 工作台，在手机上指挥就行。Grok 和 Codex 这两个席位不需要 API key，也不按 token 付费，用的就是你已经订好的订阅。可选的 Gemini 席位不在此列，它走自己的 CLI 和鉴权，我们这边用的是免费层 key。

## From the commander's seat / 指挥官视角

I'm not a professional developer. Most of this happens on my phone (couch, bed, wherever): I type something like "build me a tool that does X" into a chat app, the orchestrator turns it into a spec I never have to read in full, the builders build, the reviewer reviews, and back comes a result and, now and then, a decision to make. The subscriptions work the night shift; I just steer.

我不是职业开发者。这套东西大部分时间是我拿着手机指挥的，在聊天框里打一句“给我做个能干 X 的工具”，后面的事交给调度员、施工方和终审。回到我手里的只有结果，偶尔再有几个要我拍板的选择。订阅在替我上夜班，我只管掌舵。

![The workbench board: dispatch overview and seats](docs/workbench-board.jpg)

![The workbench in 3D: an office where each desk is a seat](docs/workbench-3d-office.jpg)

*The board this kit runs on, from the commander's phone: the dispatch overview (4 seats on roster, 7 tasks delivered) and its 3D office, where each desk lamp shows a seat's live status. / 这套 kit 实际跑在上面的看板，指挥官手机截图：调度总览（在列席位 4、已交付任务 7）和 3D 办公室 — 每个工位的灯就是那个席位的实时状态。*

## How it works / 怎么运转

```
You （指挥官， phone / 手机）
  │  plain-language requests, final decisions
  ▼
Orchestrator （调度员， a chat AI）
  │  writes a written spec （任务书） for every job
  ├──────────────► Grok Build (builder / 施工方）
  │                  headless: grok --always-approve -p "<spec>"
  ├──────────────► Codex (reviewer / 终审）
  │                  headless: codex exec --sandbox read-only < /dev/null
  ▼
Verified result back to your phone
```

It rests on three rules. Every job starts as a written spec (file-by-file requirements, hard constraints, how the result will be checked), so the builder has almost no room to improvise. The builder never reviews its own work: a different model does, read-only, and the orchestrator checks the claims itself by re-running the tests and reading the diff before anything reaches you. And every stall or failure becomes a line in the playbook; two of those are already baked into the scripts below.

这套东西靠三条规矩运转。每单活先写成任务书（逐文件的需求、硬约束、验收办法），施工方几乎没有即兴发挥的空间。施工方不给自己批卷：换一个模型只读终审，调度员再亲自核对它的话，重跑测试、看 diff，都对上了才交到你手里。每次卡壳都记进手册，失败不翻篇；其中两条经验已经固化进下面的脚本里了。

## What's inside / 仓库内容

| Path | What it is |
| --- | --- |
| `playbook/` | The playbook, in Chinese: roles, dispatch flow, hard-won pitfalls（中文手册：角色分工、派工流程、踩坑清单） |
| `templates/` | Copy-paste templates: spec (任务书), review request, handoff note（可直接套用的模板：任务书、审查请求、交接说明） |
| `scripts/dispatch.py` | Sends a spec file to Grok Build, headless, with the flags that actually work（把任务书无头派给 Grok Build，能跑通的参数都配好了） |
| `scripts/review.py` | Sends a repo to Codex for a read-only review. stdin has to be closed or it hangs（把仓库交给 Codex 只读审查；stdin 必须关掉，不然会挂死） |
| `scripts/dispatch-grok.sh` / `dispatch-codex.sh` / `dispatch-gemini.sh` | Thin bash wrappers for one-off dispatches to all three seats, with the same pitfall fixes baked in (`--always-approve`, `< /dev/null`, Gemini prompt-length guard)（三个席位的一次性派工脚本，同样的避坑处理都内置了） |
| `templates/charter-template.md` | A fill-in charter: roles, seats, the five dispatch rules and the cost rule（填空式章程：角色、席位、五条派工规矩和成本规矩） |
| `examples/` | One complete real case, traced end to end. Not a demo（一个完整的真实案例，全程留痕，不是演示） |

## Quick start / 快速开始

You need Python 3.10+, the Grok Build CLI (`grok`, logged in) and the Codex CLI (`codex`, logged in). The `gemini-api` CLI, configured with its own key, is optional and only matters for the Gemini dispatch wrapper.

需要 Python 3.10+、Grok Build CLI（`grok`，已登录）和 Codex CLI（`codex`，已登录）。`gemini-api` CLI 是可选项，配好它自己的 key，只有用 Gemini 派工脚本时才需要。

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

先说实话：这**不是**同类里的第一个，也不是最强的。带开发团队的请看成熟的编排器：[awslabs/cli-agent-orchestrator](https://github.com/awslabs/cli-agent-orchestrator)、topology-loop 或 mco。它们比这套更通用、更工程化。

This kit is for a different seat: a solo creator, not a dev org. The "team" is you plus AI subscriptions, and it drives the CLIs of the ones you already pay for (Grok, Codex) instead of metered API calls, so there are no API fees. You direct everything from a chat app on your phone; the orchestrator pattern is built around that, not around an IDE.

这套东西服务的是另一个位置：单人创作者，不是开发组织。所谓“团队”，就是你加上一堆 AI 订阅。它驱动的是你已经付费的订阅的 CLI（Grok、Codex），不是按量计费的 API 调用，所以没有 API 费用。一切都在手机聊天 App 里指挥；这套调度模式就是围着手机设计的，不是围着 IDE。

It isn't only for code. The same dispatch pattern runs X research, drafting, reviews and everyday life and business errands. The playbook, templates and pitfall list are written in Chinese, for Chinese-speaking solo builders. And `examples/` has an actual project (spec → build → tests → review) made with this exact workflow, timestamps and failures included.

它也不止写代码。同一套派工模式还跑 X 调研、起草、审查和日常的生活商务杂事。手册、模板和踩坑清单都是中文写的，给说中文的单人开发者用。`examples/` 里是一个用这套流程做出来的真实项目（任务书 → 施工 → 测试 → 终审），时间戳和失败记录都在。

## The proof / 实跑案例

[`examples/grok-x-digest-case.md`](https://github.com/Ievdongxx/ai-workbench-kit/blob/master/examples/grok-x-digest-case.md) follows a real open-source CLI, grok-x-digest (the sibling project), from a one-line idea to tested, working software, using nothing but this kit's workflow. A few numbers from that run: the first dispatch failed outright (headless approval stall, zero files written). The retry produced a working version in about a minute. The review loop then failed the code twice, and the test suite grew from 4 tests to 24 before it passed. The failures are left in the trace rather than edited out, and the stall's fix is baked into `scripts/dispatch.py`.

[`examples/grok-x-digest-case.md`](https://github.com/Ievdongxx/ai-workbench-kit/blob/master/examples/grok-x-digest-case.md) 记录了一个真实的开源 CLI — grok-x-digest（姊妹项目）— 从一句话想法到测试通过的可用软件，全程只用这套工作流。那次的几个数字：第一次派工直接失败（无头模式卡在审批上，一个文件都没写出来）；重试后一分钟左右出了可用版本；之后终审把代码打回了两次，测试从 4 个涨到 24 个才通过。失败都留在记录里没删，卡壳的修法已经固化进 `scripts/dispatch.py`。

## License

MIT
