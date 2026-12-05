# Review Checklist / 审查清单

> The orchestrator runs this checklist on every worker delivery before it reaches
> the commander. A failed item means the work goes back, not forward.
>
> 调度员在把产出交给指挥官之前，逐项过这张清单。任何一项不过，产出打回，不交付。

## Correctness / 正确性
- [ ] Re-ran the tests / commands myself — did not trust the worker's own report（复跑了测试，没有轻信执行席位自己的汇报）
- [ ] Facts, numbers, names, and links checked against sources（事实、数字、人名、链接都对过源头）
- [ ] Output matches the spec's format exactly（产出格式与任务书逐项对得上）

## Safety / 安全
- [ ] No external action was taken without the commander's approval — no publishing, submitting, paying, or account changes（没有未经指挥官点头的外发动作）
- [ ] No secrets, credentials, or personal data in the output or the trace（产出和留痕里没有密钥、凭据、个人隐私）
- [ ] Nothing sensitive was sent to a seat whose terms allow training on inputs（敏感内容没有发给会拿输入训练模型的席位）

## Quality / 质量
- [ ] This is not a first draft — weak parts were sent back and fixed（这不是第一稿，弱的部分打回改过）
- [ ] For important work, a second seat cross-reviewed it（重要产出有第二个席位交叉复核）
- [ ] Known limitations are stated in the delivery, not hidden（交付时如实写明未完成项和局限）

## Trace / 留痕
- [ ] Spec, executing seat, raw output, and this review verdict are filed under `tasks/<task-name>/`（任务书、执行席位、原始产出、审查结论都已归档）
