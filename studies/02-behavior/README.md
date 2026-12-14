# 02 · 错误隔离的粒度

[研究首页](../../README.md) · [实验脚本](probe.py) · [预期矩阵](expected.json)

[staticjinja #202](https://github.com/staticjinja/staticjinja/pull/202) 属于前一项研究中最后提出修改的账号合并、其后无 User 正式批准的组。[评审意见](https://github.com/staticjinja/staticjinja/pull/202#pullrequestreview-3133631540)讨论把异常处理移到上层。[合并版本](https://github.com/staticjinja/staticjinja/commit/35350d093cf16edb128320371f3fc3a4b9f7ac60)最终在每个模板的加载与渲染处处理异常。

## 构造反例

[依赖解析](https://github.com/staticjinja/staticjinja/blob/35350d093cf16edb128320371f3fc3a4b9f7ac60/src/staticjinja/staticjinja.py)会在局部模板变化时重新渲染所有普通模板。探针在临时目录建立共享文件和两个页面。正常页面引用共享文件，磁盘上先写入旧结果。另一个页面有 Jinja 语法错误。通过交换文件名控制遍历顺序，先验证真实依赖列表，再发出一次 modified 事件。

| 同一次共享文件变更 | 错误在前，回调 / 正常页 | 错误在后，回调 / 正常页 |
|---|---|---|
| [父提交](https://github.com/staticjinja/staticjinja/commit/9a3a648de67c90e0c720c597b91e70fd7b00a04b) | 抛错 / 旧 | 抛错 / 新 |
| 父提交 + 回调外层捕获 | 返回 / 旧 | 返回 / 新 |
| [合并提交](https://github.com/staticjinja/staticjinja/blob/35350d093cf16edb128320371f3fc3a4b9f7ac60/src/staticjinja/reloader.py) | 返回 / 新 | 返回 / 新 |

外层捕获由本实验构造，表示包裹一次事件回调的做法，未声称 PR 曾提交过此版本。异常抵达外层时循环已经中断。只检查无异常返回，会失去正常页面是否更新的信息。

## 复现与限制

```sh
git clone https://github.com/staticjinja/staticjinja.git .data/staticjinja
python studies/02-behavior/probe.py .data/staticjinja
```

使用 Python 3.12 和 Jinja2 3.1.6。脚本从固定 Git 对象提取上游 Python 包，每种实现单独启动进程。三种实现各运行一次单页面检查和两种批量顺序，共 9 次。输出为回调是否正常返回和正常页面的磁盘内容。

另在合并版本单独运行上游 `tests/test_reloader.py`，4 项通过。上游新增用例直接调用事件处理器并检查错误日志，本实验的单页检查只关心调用是否返回，不声称外层对照通过上游测试。实验没有启动操作系统文件监听线程，没有测试并发写入、非模板异常或其他项目。这里得到的是一个能区分实现的输入，不能推出同类缺陷的频率。
