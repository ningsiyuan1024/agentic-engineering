# Agentic Engineering

面向 3–30 人研发团队的 Coding Agent 工程研究。沿着 Issue 到合并提交，追踪自动评审漏掉的行为变化，以及多轮返工中的重复执行。

[质量研究](research/quality.md) · [返工回放](atlas/README.md) · [国内团队实践](reading/team-practices.md) · [工作台设计与原阅读清单](research/workbench.md)

## 01　95 分的补丁仍然丢失了异常类型

Ailoy [#576](https://github.com/brekkylab/ailoy/issues/576) 要求工具执行失败后，模型仍能收到结果。三份实现都通过共同 Rust 用例，两位匿名评审选中了同一份补丁。它得到 95 分。

上游维护者用没有消息正文的 `ValueError()` 试了一次。模型只收到一个空的错误前缀。另一项实验把异步错误替换成空值，原 Rust 模块测试仍然通过。

| 证据 | 暴露的问题 | 合并时的处理 |
|---|---|---|
| [Python 绑定对照](https://github.com/brekkylab/ailoy/pull/643#discussion_r4736206806) | 转字符串时丢失异常类 | 保留异常类，同步修改绑定断言与示例 |
| [异步路径变异测试](https://github.com/brekkylab/ailoy/pull/643#discussion_r4736206852) | 同步路径的测试无法约束异步错误 | 同一组断言覆盖同步和异步两条路径 |

[三张工单的九份补丁](cases/ailoy-575-577/) · [原始评分](cases/ailoy-575-577/scores.csv) · [合并提交](https://github.com/brekkylab/ailoy/commit/aa0f0be713107888d6622ad70144b24864a6db42)

## 02　五组回放全部通过，仍有四种错误逃过检查

针对重复评审、反馈冲突、自触发、发布回执和跨仓联调，构造了 5 组事件序列。按操作和 SHA 去重会漏掉 4 次必要执行。加入上下文后，策略满足了 18 个预设决策，但会在维护者推翻旧意见时继续暂挂，也会让迟到的超时覆盖已确认的回执。

修复后对同一个控制器注入 10 种单点错误。原五组回放检出 **6/10**，再加入四组边界序列后检出 **10/10**。这是定向回归实验，不能估算线上缺陷率。

[逐事件对照](atlas/) · [变异测试源码](atlas/quality.js) · [另一组证据 · Harbor 2/8 → 5/8 → 8/8](cases/harbor-4219.md)

## 复现

下载[仓库压缩包](https://github.com/ningsiyuan1024/agentic-engineering/archive/refs/heads/main.zip)，解压后打开 `atlas/index.html`。可调整五项评审权重、揭晓匿名作者，或逐步回放五个场景。无需 API Key。

```sh
python3 atlas/measure.py --check
node atlas/test.js
node atlas/quality.js
```

## 工程背景

[自用 Symphony 工作流](workflows/sylan.md) · [Matt Pocock](workflows/matt.md) · [Lauren Tan](workflows/pstack.md) · [Addy Osmani](workflows/addy.md)

[架构](ARCHITECTURE.md) · [技术决策](DECISIONS.md) · [工作台路线图](ROADMAP.md)。云端常驻、跨仓调度与遥测属于工作台设计。当前可运行范围为本地分析与事件回放。
