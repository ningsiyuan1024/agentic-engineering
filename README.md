

AI coding 像一座丰饶担又无序生长的花园，工程师的职责变成了在疯长的藤蔓里修剪、除草，并把最健康的枝条引向正确的方向。

<img width="1920" height="1920" alt="image" src="https://github.com/user-attachments/assets/3af0f751-f732-4dc9-b6a7-1c2587b732ee" />


## 四位coding园艺师

我希望通过真实开源贡献，研究不同 AI Coding 工程体系如何影响交付质量、效率与成本，并逐步演进自己的软件工厂。

| 生产线 | 工程体系 | 实践案例 |
| --- | --- | --- |
| [Sylan](workflows/sylan.md) | 基于symphony搭建的自有 Engineering Workflow| — |
| [Matt Pocock](workflows/matt.md) | 原生 skills | [Harbor #4219 · Claude Code 用量统计](cases/harbor-4219.md) |
| [Lauren Tan](workflows/pstack.md) | 原生 pstack · Skills / Playbooks / Principles | — |
| [Addy Osmani](workflows/addy.md) | 原生 Agent Skills | — |

[不同园艺师处理同一组 Ailoy 工单的效果对比](cases/ailoy-575-577/README.md)


## 尝试让每位Coding园艺师自主选择策略和工具

```mermaid
flowchart TD
    H[Human] --> P[Linear · Shared Issue Pool]
    I[Issue Scout] --> P
    D[Production Lines · Discovery] --> P
    P --> O[Symphony · Always-on Orchestrator]
    O <--> M[Model Planner · Astra Ultra]
    O --> S
    O --> T
    O --> L
    O --> A
    subgraph Lines["Four Independent Production Lines"]
      direction LR
      S["Sylan<br/>Isolated Profile<br/>Native Skills · Worktree · Session<br/>Subagents · HITL · Verification<br/>PR Lifecycle"]
      T["Matt Pocock<br/>Isolated Profile<br/>Native Skills · Worktree · Session<br/>Subagents · HITL · Verification<br/>PR Lifecycle"]
      L["Lauren Tan<br/>Isolated Profile<br/>Native Skills · Worktree · Session<br/>Subagents · HITL · Verification<br/>PR Lifecycle"]
      A["Addy Osmani<br/>Isolated Profile<br/>Native Skills · Worktree · Session<br/>Subagents · HITL · Verification<br/>PR Lifecycle"]
    end
    S -.-> X[OpenTelemetry · Traces / Metrics / Logs / Artifacts]
    T -.-> X
    L -.-> X
    A -.-> X
    X --> E[Experience Store]
    E --> V["Sylan Self-Evolution<br/>Observe → Hypothesize → Experiment → Evaluate → Promote"]
    V --> S
    classDef sylan fill:#64748b,stroke:#475569,color:#fff
    classDef matt fill:#2563eb,stroke:#1d4ed8,color:#fff
    classDef lauren fill:#9333ea,stroke:#7e22ce,color:#fff
    classDef addy fill:#15803d,stroke:#166534,color:#fff
    class S sylan
    class T matt
    class L lauren
    class A addy
```


## 文章精选

| 主题 | 文章 |
| --- | --- |
| 工作流设计 | [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/005d8f6e8ec057b738adcd08a08b30db0478402d/pstack) |
| 工作流设计 | [Matt Pocock · ask-matt](https://github.com/mattpocock/skills/blob/main/skills/engineering/ask-matt/SKILL.md) |
| 软件工厂 | [LobeHub 一线复盘：实践 Super-Agent 半年后，我们对于 Agent 工程的思考](https://hub.baai.ac.cn/view/59827) |
| 全栈开发实践 | [CodeBuddy 三位一体 AI 全栈开发落地实践](https://mp.weixin.qq.com/s/v92Bl-W9hp65eb5TBfNlrA) |
| 成本与效能 | [Uber · Running a Software Factory Efficiently at Uber Scale](https://www.uber.com/us/en/blog/efficient-software-factory/) |
| 验证、审查与上线 | [美团 · 31 万行代码 AI 重构](https://tech.meituan.com/2026/05/07/Agent-AI-Coding.html) |
\

</details>
