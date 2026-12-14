# Agentic Engineering

**研究 Coding Agent 进入团队后，一项需求从提出到稳定交付，要付出多少验证、返工和维护成本。**

一张 PR 合并时，GitHub 记录了谁按下合并按钮。它没有记录谁重新读了代码、哪条断言拦下了回归，也没有告诉我们两周后要不要再修一次。这个项目把这些问题拆成可以分别检验的研究。

[01 · 评审轨迹](studies/01-review/)　[02 · 行为实验](studies/02-behavior/)　[03 · 复核分配](studies/03-triage/)　[研究计划](RESEARCH.md)　[下载交互版](https://github.com/ningsiyuan1024/agentic-engineering/raw/main/index.html)

## 01　没有后续批准的 PR，最终由谁合并

在 AIDev-pop 的 361,296 张 Agent PR 中，筛出 2,367 个仓库里 **7,175 张**合并前收到过正式修改要求的 PR。以最后一次要求为起点，重新计算批准和合并账号之间的关系。

![无后续 User 批准时，原评审账号合并占比为 85.01%，排除 Copilot 样本后为 62.34%](site/figure.svg)

1,594 张没有后续 User 批准记录，其中 1,355 张由最后要求修改的账号合并。把缺失批准直接计为无人把关，会忽略这条交付路径。同一账号的合并动作也无法证明它验证了修复。

最影响解读的是仓库分布。无后续批准组中，722 个仓库只有 9 个同时贡献了 Copilot 与其他标签的样本。**不能把比例差解释为 Agent 能力差。**

[查询逻辑](studies/01-review/cohort.sql) · [完整交叉表与敏感性分析](studies/01-review/results.json) · [数据来源](https://huggingface.co/datasets/hao-li/AIDev/tree/b8dc67df93e7c11f6f20c84129db7232eb1ec253)

## 02　同样捕获异常，网页却没有更新

从上面的 1,355 张 PR 里取出 [staticjinja #202](https://github.com/staticjinja/staticjinja/pull/202)。评审讨论涉及异常处理应该放在哪一层。我们用真实父提交、合并提交和一个外层捕获对照，检查共享模板变化后两个依赖页面的渲染结果。

| 实现 | 单个错误页面 | 错误页面在前，正常页的内容 | 错误页面在后，正常页的内容 |
|---|---|---|---|
| 父提交 | 抛出异常 | 旧 | 新 |
| 外层捕获对照 | 正常返回 | **旧** | 新 |
| 合并版本 | 正常返回 | 新 | 新 |

只检查回调是否抛错，两个修复方案都过关。把错误模板放在前面，再检查另一个页面的输出，差异才出现。后续验证规则应覆盖同一次事件影响的其他对象。

[上游评审](https://github.com/staticjinja/staticjinja/pull/202#pullrequestreview-3133631540) · [实验边界](studies/02-behavior/) · [行为探针](studies/02-behavior/probe.py)

## 03　每十次运行只加审两次，优先检查哪两次

为多模型团队实现一个[额外复核调度器](studies/03-triage/triage.py)。各模型分别建立成本分布，再把本次成本换成模型内分位数。这样，低单价模型的一次异常长运行也有机会进入队列。

在 SWE-bench Verified 的 500 道题、11 种模型配置上回放 5,500 条运行记录。固定 1,100 个名额，按绝对成本排序覆盖 458 次未解决运行，按模型内成本分位数覆盖 **531 次**。使用历史判题标签的监督分桶覆盖 532 次。30 轮重排后，后两者平均命中 528.13 和 528.73 次。

分位数方案仍漏掉 1,046 次未解决运行。它只调度额外复核，保留所有基础检查。回放没有测量修复成功率、人工时间或线上质量。

[复现与数据](studies/03-triage/) · [Symphony 接入设计](studies/03-triage/integration.md) · [SWE-bench 原始提交](https://github.com/SWE-bench/experiments/tree/40f164d5b8f1d249bf95a6df8b74b577fd8e519d/evaluation/verified)

## 复现

交互版是单文件 HTML。下载后用浏览器打开，可切换 Agent 标签、统计口径和模板顺序。也可以下载[完整仓库](https://github.com/ningsiyuan1024/agentic-engineering/archive/refs/heads/main.zip)后打开根目录的 `index.html`。

使用 Python 3.12 和 Git。以下命令在仓库根目录执行。

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests
python site/build.py

# 行为实验，仅需上游 Git 仓库
git clone https://github.com/staticjinja/staticjinja.git .data/staticjinja
python studies/02-behavior/probe.py .data/staticjinja

# 全量重算约下载 1.68 GB，默认对照已提交的聚合结果
python studies/01-review/study.py .data/aidev --download
```

研究 01 的数据来自 Hao Li、Haoxiang Zhang、Ahmed E. Hassan 的 [AIDev](https://huggingface.co/datasets/hao-li/AIDev)（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）。本仓库按事件时间筛选、关联并聚合，未分发原始评论。研究结果截至 2026-03-31。
