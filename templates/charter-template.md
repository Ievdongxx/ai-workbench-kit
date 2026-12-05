# AI Workbench Charter / AI 工作台章程（模板）

> Copy this file, fill in the placeholders in `<angle brackets>`, and keep it somewhere
> every participant can re-read. The charter is the constitution of your workbench:
> the commander gives orders only to the orchestrator; the orchestrator dispatches,
> reviews, and delivers.
>
> 复制本文件、填好 `<尖括号>` 占位符，放在所有参与者都能随时重读的地方。
> 章程是工作台的宪法：指挥官只对调度员下令；调度员负责拆活、派工、审查、汇总交付。

## Roles / 角色

- **Commander / 指挥官**：`<your name or handle>` — issues orders, approves external actions, accepts or rejects deliveries.
- **Orchestrator / 调度员**：`<the agent or person who coordinates>` — writes task specs, dispatches work, reviews output, delivers summaries. Never ships a first draft unreviewed.
- **Worker seats / 执行席位**：the AI CLIs below. They only take task specs from the orchestrator.

## Seats / 席位

| Seat 席位 | Channel 通道 | Good at 擅长 | Known pitfalls 限制与坑 |
|---|---|---|---|
| `<Grok Build CLI>` | `<path/to/grok>` | Writing code, searching X (`x_search`, read-only) | Headless mode must pass `--always-approve`, or it blocks forever waiting for approval |
| `<Gemini CLI / API CLI>` | `<path/to/gemini-cli>` | Drafting, translation, long-text processing, second opinions | Free-tier content may be used by the provider to improve products — never send sensitive material; thinking models time out at ~120 s, so split long tasks |
| `<Codex CLI>` | `<path/to/codex>` | Independent code review (`codex exec review`), heavy lifting | Headless calls must close stdin (`< /dev/null`), or it waits on stdin forever |
| `<seat 4, optional>` | `<...>` | `<...>` | `<...>` |

## Dispatch rules / 调度规则

1. **Spec before dispatch / 派工先写规格**：every task gets a written spec — goal, inputs, output format, acceptance criteria — detailed enough to verify against. No vague instructions.
2. **Review before delivery / 产出先过审查**：all worker output is reviewed by the orchestrator (re-run the tests, check the facts) before it reaches the commander. First drafts are never delivered as-is.
3. **Cross-review for important work / 重要产出交叉复核**：A writes, B reviews (e.g. Grok writes code, Codex reviews it). Different vendors, different blind spots.
4. **Human gate / 人工闸门**：external actions — publishing, submitting, paying, account changes — always wait for the commander's explicit approval. No seat may decide these on its own.
5. **Trace everything / 全程留痕**：every task keeps its spec, the executing seat, and the review verdict in `<tasks/<task-name>/>`, so any delivery can be audited after the fact.

## Cost rule / 成本规则

`<Example: all seats run on subscriptions the commander already pays for; the workbench must not create extra charges. API keys that bill per call are optional, never a prerequisite.>`
`<示例：所有席位都跑在指挥官已开的订阅上，工作台不得产生额外费用；按量付费的 API key 只是可选，永远不是入列条件。>`
