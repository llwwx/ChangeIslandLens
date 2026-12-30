<div align="center">

<img src="assets/banner.zh-CN.svg" alt="ChangeIslandLens · 右下像元有三条不确定边" width="100%">

**定位细碎变化斑块，逐边区分已知背景、无数据和栅格外部。**

[English](README.md) · **简体中文** · [持续集成](https://github.com/llwwx/ChangeIslandLens/actions/workflows/ci.yml)

[快速开始](#快速开始) · [集成示例](#集成示例) · [输入与输出](#输入与输出) · [命令行参考](#命令行参考) · [开发验证](#开发验证)

</div>

小斑块可能只是大片变化露出的一角。根据面积筛除之前，先看清**斑块四周实际接触了什么**。

## 一分钟上手 · 变化斑块的边界真的完整吗

一个孤立的变化像元有两边临近图外，一边临近无数据区。小斑块像元占比通过了检查，但四条边中有三条无法确认。设置 `max_uncertain_edge_fraction: 0.5` 即可发现。

在仓库根目录使用 Python 3.11+，无需安装。

```bash
python changeislandlens.py examples/open_boundary.json --json
```

[完整输入](examples/open_boundary.json) · [完整报告](examples/open_boundary.report.json) · 退出码 `1` · `details.components[1].edges`

```json
{"background": 1, "nodata": 1, "outside": 2}
```

逐斑块统计邻接背景、无数据区和图外的外露边数。后两者之和除以全部外露边数得到不确定周长占比，超过可选的 [0,1] 门槛即复核。连通性控制像元归属，即便采用八邻域，对角接触也不增加周长。这里按网格边数计量，不换算物理长度。

<img src="assets/demo.zh-CN.svg" alt="open_boundary.json 的终端结果及退出码 1" width="100%">

## 为什么用 ChangeIslandLens

- 对角相邻改变连通关系。
- 微小孤岛过多。
- 未知像元被当成背景。

<img src="assets/concept.zh-CN.svg" alt="右下像元有三条不确定边" width="100%">

左侧是已知背景，上方没有数据，右边和下边位于图外。只有一条边能确认变化到此为止。

## 快速开始

在仓库根目录使用 **Python 3.11 或更高版本** 即可运行，只需标准库。

```bash
python changeislandlens.py examples/clean.json
python -m pip install .
changeislandlens examples/clean.json --json
```

下一条命令预期返回退出码 1。查看报告即可定位触发复核的原因。

```bash
changeislandlens examples/flagged.json
```

## 工作原理

逐个标记变化像元连通域，报告大小、是否接触图像边界和外接框 `[top, left, bottom, right]`，不含下界行和右界列。像元数小于 `min_pixels` 的连通域内变化像元数除以全部变化像元数，得到小区域占比。没有变化像元时占比为零。

## 集成示例

### 只改一处，验证判定边界

在内存中修改通过检查的样例，观察判定如何改变。原文件保持不变。

```python
import json
from pathlib import Path
from changeislandlens import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["max_small_fraction"] = 0.24
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

预期摘要

```json
{
  "components": 2,
  "changed_pixels": 4,
  "small_pixels": 1,
  "small_fraction": 0.25
}
```

### 持续集成检查

安装后可在流水线中运行通过样例并保存 JSON 报告。将输入路径换成自己的文件即可执行相同检查。

```bash
changeislandlens examples/clean.json --json > report.json
```

## 输入与输出

`mask` 为非空矩形网格，最多 1,000,000 个像元。整数 `1` 表示变化、`0` 表示背景，`null` 表示未知。`connectivity` 取 4 或 8，`min_pixels` 为 1 至 10⁹ 的整数，`max_small_fraction` 位于 [0, 1]。

下表列出 [clean.json](examples/clean.json) 和 [flagged.json](examples/flagged.json) 的字段。括号内为集合大小，横线表示该样例未提供此字段。

| 输入字段 | clean | flagged |
| --- | --- | --- |
| `mask` | 数组 (3) | 数组 (3) |
| `connectivity` | `4` | `4` |
| `min_pixels` | `2` | `2` |
| `max_small_fraction` | `0.3` | `0.1` |

报告包含版本 `schema_version`、布尔判定 `ok`、摘要 `summary` 和明细 `details`。以下为两份样例的实测摘要。

| 摘要字段 | clean | flagged |
| --- | --- | --- |
| `components` | `2` | `2` |
| `changed_pixels` | `4` | `4` |
| `small_pixels` | `1` | `1` |
| `small_fraction` | `0.25` | `0.25` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## 命令行参考

```text
changeislandlens [-h] [--version] [--json] input
```

使用 `--json` 输出结构化报告，`--version` 查看版本，`-h` 显示帮助。

| 退出码 | 含义 |
| ---: | --- |
| 0 | 输入通过了所配置的检查。 |
| 1 | 输入有效，检查结果需要复核。请查看 `details`。 |
| 2 | 命令或输入有误。请查看标准错误流后再试。 |

## 适用范围与限制

面积按像元计，换算成地面面积还需空间元数据。检查不会修改掩膜，也无法判定检测到的变化是否真实发生。

## 开发验证

<img src="assets/badges.zh-CN.svg" alt="Python 3.11+，零运行依赖，版本 0.1.0，Ruff 0.17.8，0BSD" height="22">

仓库的[工作流](.github/workflows/ci.yml)覆盖 Linux、Windows、macOS 和 Python 3.11、3.12。可在干净的环境中从仓库根目录用 Bash 复核。

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[测试](tests/) · [贡献指南](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

## 许可证

[Zero-Clause BSD (0BSD)](LICENSE)
