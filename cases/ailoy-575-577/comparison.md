# Ailoy 三线对照

基线为 42c2511edcfc869001480500c92a6592662aa931。每个补丁独立应用于该提交。共同用例使用 Linux、Rust 1.98.0、无默认特性的 Rust 库测试。绑定列指 Python 与 Node 两个原生模块的编译结果。

| Issue | 实现线 | 提交 | Diff | 共同用例 | 绑定编译 |
|---|---|---|---|---|---|
| [#575](https://github.com/brekkylab/ailoy/issues/575) | addy | b9a0fb1a5f2935f46e25a571dbdb941084962463 | [575-addy.patch](575-addy.patch) | 通过 | 通过 |
| [#575](https://github.com/brekkylab/ailoy/issues/575) | matt | 394ed3319161e25fa45d2d57373d345353f69caf | [575-matt.patch](575-matt.patch) | 通过 | 通过 |
| [#575](https://github.com/brekkylab/ailoy/issues/575) | lauren | 59b20c7bff9c5852d3a4ae319107ef10aacfb23d | [575-lauren.patch](575-lauren.patch) | 通过 | 通过 |
| [#576](https://github.com/brekkylab/ailoy/issues/576) | addy | a707feee01f2c2f0991a6a1c8d8fd0a1d5da62cb | [576-addy.patch](576-addy.patch) | 通过 | 通过 |
| [#576](https://github.com/brekkylab/ailoy/issues/576) | matt | 5c22e672341bad124969da66f33ec5882acd3088 | [576-matt.patch](576-matt.patch) | 通过 | 通过 |
| [#576](https://github.com/brekkylab/ailoy/issues/576) | lauren | 7bc4d0634aef31b91e8523d52c0edff8484cd8de | [576-lauren.patch](576-lauren.patch) | 通过 | 通过 |
| [#577](https://github.com/brekkylab/ailoy/issues/577) | addy | 3678d4792408d41320d5b96e981cb557d47c22dc | [577-addy.patch](577-addy.patch) | 通过 | 通过 |
| [#577](https://github.com/brekkylab/ailoy/issues/577) | matt | 88da29c0d478874938c518d729b2ce1294a18980 | [577-matt.patch](577-matt.patch) | 通过 | 通过 |
| [#577](https://github.com/brekkylab/ailoy/issues/577) | lauren | d0cb3de6575fdda2ae818d4a80aedb6a15edcef6 | [577-lauren.patch](577-lauren.patch) | 通过 | 通过 |

common.py 包含三个共享探针。#575 检查模型实际接收到的用户消息，#576 检查错误和合法字符串的 part 类型及调用 ID，#577 检查单个 delta 的输出、usage、finish reason、错误和流结束。local-error.py 是附加探针，让同步工具返回 Rc<str> 错误。
## 实现和审查

三个 Codex 会话各持有一条作者线，每个会话连续处理三张工单。九个 worktree 各从相同基线创建。入口、叶技能和复核环节按作者资料手动路由。Addy 使用 e997ac5，Matt 使用 6f7f783，Lauren 使用 b7b93c3。此实验未运行完整 Symphony 调度或原生 Cursor 宿主。

| 工单 | Addy | Matt | Lauren |
|---|---|---|---|
| 575，Rust 字符串输入 | 修改核心转换、运行入口、Quickstart 与 hello 示例。绑定保留既有转换。 | 首轮只改核心和已有测试。复核发现绑定重复构造用户消息，两种语言由此改为调用 Rust 转换，同时更新示例。 | 从模型实际收到的消息验证角色、文本和顺序。两个绑定采用核心转换；另行修订公开 SDK 方法表。 |
| 576，工具错误 | 用共享构造函数给错误文本统一加前缀，因此旧运行时消息也发生变化。复核明确把对外措辞列为维护者需要确认的选择。 | 回调错误采用 tool failed 前缀，保留原有运行时文案。同步和异步都走 boxed future，因而同步错误也受 Send 和静态生命周期限制。 | 复核时把 error 前缀移入共享构造函数，更新旧运行时错误断言和 SDK 文档。专门测试长得像错误的成功字符串仍然是普通值。 |
| 577，流式推理回退 | 在模型 trait 增加可覆盖的方法，供默认实现和两个绑定委托。测试单次成功、错误和流结束；SDK 表格仍有旧要求。 | 同样增加 trait 方法，删掉脚本模型自己的流实现，用已有 Agent 流程覆盖默认路径，订正 SDK 方法表。 | 提取接收推理 future 的公开函数。独立测试除文本、错误和结束以外还检查 usage 与 finish reason，更新指南示例及 SDK 表。 |

## 如何解释结果

九份补丁都保留在本地。每个共同用例只验证对应的一组行为，详见日志中的测试名和通过计数。绑定编译和语言绑定的运行时测试是两种验证。附加的同步工具错误类型测试使用 Rc<str>，它能显示错误但不能在线程间传递。Addy 和 Lauren 的实现接受该类型，Matt 的实现在编译期报 E0277。工单没有指定必须接受这种类型。

三个会话使用同一模型环境，每种配置每题运行一次。Addy 的完整技能阅读发生在复核阶段，Matt 自行完成需求和规范双轴复核，Lauren 在复核时另开独立子代理审注释。这些证据适合比较具体实现，无法单独量化某项 skill 的因果效果。