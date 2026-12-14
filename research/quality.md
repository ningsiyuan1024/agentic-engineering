# 从补丁评分追到合并提交

[首页](../README.md) / 质量研究 01

## 质量信号的边界

Ailoy 的三个 Codex 会话分别处理同样三张工单。每项配置只运行一次。九份实现通过对应 Rust 行为用例，Python 和 Node 原生模块编译成功。共同用例从 Lauren 线提取，[脚本](../cases/ailoy-575-577/common.py)还将 #576 的消息断言放宽为后缀匹配。这个设计有两个限制。参考实现参与了验收标准的形成，且 Rust 路径看不到 Python 异常如何转成文本。

| 工单 | 首选均分 | 上游额外证据 | 合并版本 |
|---|---:|---|---|
| #575 用户字符串 | 100 | [评审者将用户角色替换成助手角色，测试按预期失败](https://github.com/brekkylab/ailoy/pull/642#pullrequestreview-6108434002) | [483a574](https://github.com/brekkylab/ailoy/commit/483a574ece02d09736a1c9551b5289efb70a0fe4) |
| #576 工具错误 | 95 | [异常类丢失](https://github.com/brekkylab/ailoy/pull/643#discussion_r4736206806)和[异步路径漏检](https://github.com/brekkylab/ailoy/pull/643#discussion_r4736206852) | [aa0f0be](https://github.com/brekkylab/ailoy/commit/aa0f0be713107888d6622ad70144b24864a6db42) |
| #577 流式回退 | 100 | [复核公开函数的使用说明和文档链接](https://github.com/brekkylab/ailoy/pull/644#pullrequestreview-6125545757) | [4f1d398](https://github.com/brekkylab/ailoy/commit/4f1d3982b29c050fcfb6e2eb6d46141fc4b0be77) |

九份候选中只有三份进入上游。提交选择早于匿名复评。三次合并只能证明修订后的版本被接受，其余六份没有可比的上游结果。

## #576 的三个不同结论

**可观察的兼容性变化。** [候选](../cases/ailoy-575-577/576-lauren.patch)从异常值提取字符串。无参数 ValueError 失去唯一有用的信息。上游改为保留异常类，并将 Python 断言、指南示例与实现一起更新。[维护者复核](https://github.com/brekkylab/ailoy/pull/643#pullrequestreview-6125545494)

**测试缺口。** 维护者故意让两个异步分支把错误吞成空值，原有模块测试依旧通过。新用例让同步与异步工具接受同一组检查，能拦截这项变异。实际候选没有吞掉该错误。把测试漏洞计作已发生的代码缺陷会高估风险。

**接口取舍。** [额外探针](../cases/ailoy-575-577/local-error.py)让同步工具返回不能跨线程的 Rc 错误。两份通过，一份编译失败。工单没有约定此项能力，因此单独记录约束，不计入缺陷。

## 评分稳健性

固定[两名评审的原始分](../cases/ailoy-575-577/scores.csv)，五项非负权重以 5 个百分点为步长，总和 100%。枚举 C(24,4) = 10,626 种组合。只比较加权均分，保留平局，不应用评选时的破平规则。

| 原首选 | 独占第一 | 并列第一 | 被反超 |
|---|---:|---:|---:|
| 575C | 10,395 | 231 | 0 |
| 576A | 10,605 | 21 | 0 |
| 577A | 10,625 | 1 | 0 |

三份首选在各维度的双人均分都没有低于对手，因此非负加权不会让它们落后。#577 的 B 和 C 更有信息量。两者前三维均分相同，B 的测试高 1 分，文档低 1.5 分。测试权重大于文档权重的 1.5 倍时 B 胜。整个网格里 B 胜 4,200 次，C 胜 5,971 次，平 455 次。网格计数不代表真实团队偏好的概率。#576 展示了这种分析的边界，任何权重都无法补上评审未观察到的行为。

## 复核方法

```sh
python3 atlas/measure.py --check
git clone https://github.com/brekkylab/ailoy.git /tmp/ae-ailoy
git -C /tmp/ae-ailoy checkout 42c2511edcfc869001480500c92a6592662aa931
python3 atlas/upstream.py /tmp/ae-ailoy
```

第二个脚本检查九份补丁是否各自可应用、三个提交是否位于上游默认分支历史，并搜索候选与合并 diff 中的两个断言标志。静态检查不执行 Rust 或绑定测试。行为结果来自[原实验](../cases/ailoy-575-577/comparison.md)和上述 PR 讨论。

下一轮应在看候选前冻结跨语言契约，按工单留出隐藏探针。独立报告确认存在行为回归的 PR 数 / 已复核 PR 数，以及被测试拦截的非等价变异数 / 有效非等价变异数。另跟踪合并后 14 天内经人工归因的修复与回滚，排除观察期不足的 PR。
