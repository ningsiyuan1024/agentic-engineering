# Agentic Engineering

面向 3–30 人技术与产品团队的研发 Agent 工作台。产品目标是把团队已有的 Claude Code、Codex 等 Agent 接入同一张共享任务看板，让常规开发、代码评审和定时巡检在后台持续运行，由团队成员把关验收。

团队成员沿用自己的终端工具，任务的进度、阻塞、改动和验收记录随卡片流转。另一位同事接手时，打开卡片就能看到上一次运行改了什么、哪些检查已经通过，以及接下来需要做的决定。

**当前进展**　仓库已收录四套工作流资料，以及三张 Ailoy 工单的九份实现与匿名评审。下文描述工作台的目标体验。[查看已有案例](../cases/ailoy-575-577/README.md) · [架构设计](../ARCHITECTURE.md) · [路线图](../ROADMAP.md)

## 一张任务卡上的协作

产品经理建卡，写明需求和验收条件。工程师选择目标仓库、执行 Agent 和工作流。Agent 在独立工作区执行，遇到阻塞时回到卡片提问。评审人可以针对具体改动留言返工，或根据当前提交的测试结果完成验收。

| 任务 | 触发方式 | 卡片上的交付物 |
| --- | --- | --- |
| 常规开发 | 成员分派需求或缺陷 | PR、测试结果、需要确认的行为变化 |
| 代码评审 | PR 创建或更新 | 对应提交的评审意见、阻塞合并的问题 |
| 定时巡检 | 按计划检查，例如每日检查主分支 CI | 新出现的失败、相关日志、待跟进事项 |

## 已有工作流与案例

| 工作流 | 可参考的工程实践 |
| --- | --- |
| [Sylan](../workflows/sylan.md) | 基于 Symphony 的自有研发工作流 |
| [Matt Pocock](../workflows/matt.md) | 用原生 skills 组织工程任务 |
| [Lauren Tan](../workflows/pstack.md) | pstack 的 Skills、Playbooks 和 Principles |
| [Addy Osmani](../workflows/addy.md) | 面向软件开发的 Agent Skills |

[Ailoy 案例](../cases/ailoy-575-577/README.md)记录了 Matt、Lauren 和 Addy 三套工作流在 Codex 上处理同一组三张工单的结果。九份实现均通过对应的共同 Rust 行为用例，匿名评审进一步比较了兼容性、接口设计和回归测试。这组材料提供了工作台验收环节的具体样本。

## 文章精选

| 主题 | 文章 |
| --- | --- |
| 工作流设计 | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/005d8f6e8ec057b738adcd08a08b30db0478402d/pstack) |
| 工作流设计 | [Matt Pocock · ask-matt](https://github.com/mattpocock/skills/blob/main/skills/engineering/ask-matt/SKILL.md) |
| 开源维护实践 | [Armin Ronacher · Building Pi With Pi](https://lucumr.pocoo.org/2026/5/24/pi-oss/)：用 Pi 维护 Pi，独立核查 Issue，再由维护者逐个审阅并行调查的结果。 |
| 软件工厂 | [LobeHub 一线复盘：实践 Super-Agent 半年后，我们对于 Agent 工程的思考](https://hub.baai.ac.cn/view/59827) |
| 全栈开发实践 | [CodeBuddy 三位一体 AI 全栈开发落地实践](https://mp.weixin.qq.com/s/v92Bl-W9hp65eb5TBfNlrA) |
| 团队研发工程化 | [AI Coding之后：搜广推团队的研发工程化探索](https://mp.weixin.qq.com/s/JlutOxhygXwdktGBVvaT9w) |
| 成本与效能 | [Uber · Running a Software Factory Efficiently at Uber Scale](https://www.uber.com/us/en/blog/efficient-software-factory/) |
| 验证、审查与上线 | [美团 · 31 万行代码 AI 重构](https://tech.meituan.com/2026/05/07/Agent-AI-Coding.html) |
