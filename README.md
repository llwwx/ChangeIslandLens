<div align="center">

<img src="assets/banner.svg" alt="ChangeIslandLens · Measure small isolated changes, spatial extent and raster-edge contacts." width="100%">

**Measure small isolated changes, spatial extent and raster-edge contacts.**

<img src="assets/badges.svg" alt="Python 3.11+, no dependencies, v0.1.0, Ruff 0.17.8, 0BSD" height="22">

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/ChangeIslandLens/actions/workflows/ci.yml)

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

</div>

## One minute · Is that change island actually bounded?

One isolated pixel touches two raster edges and one nodata cell. Its size passes the small-pixel budget, yet three of its four sides are uncertain. Try `max_uncertain_edge_fraction: 0.5`.

Run from the checkout with Python 3.11+. No install needed.

```bash
python changeislandlens.py examples/open_boundary.json --json
```

[Input](examples/open_boundary.json) · [Full report](examples/open_boundary.report.json) · Exit `1` · `details.components[1].edges`

```json
{"background": 1, "nodata": 1, "outside": 2}
```

For each component, count exposed pixel sides along background, nodata and the outside of the raster. The last two divided by all exposed sides give the uncertain fraction. A value above the optional [0,1] cap triggers review. Connectivity controls membership. Even with 8 neighbors, a shared corner contributes zero perimeter. Counts are grid sides, with no physical length correction.

## Why ChangeIslandLens?

- Diagonal contact changes connectivity.
- Tiny islands dominate the mask.
- Unknown cells are mistaken for background.

<img src="assets/concept.svg" alt="Compare clean and flagged examples · max_small_fraction" width="100%">

## Quick start

Run the script directly from the checkout with **Python 3.11+**. The runtime uses only the standard library.

```bash
python changeislandlens.py examples/clean.json
python -m pip install .
changeislandlens examples/clean.json --json
```

The next command intentionally exits with code 1. Inspect the report to see why the example needs review.

```bash
changeislandlens examples/flagged.json
```

<img src="assets/demo.svg" alt="ChangeIslandLens terminal output for both fixtures, exit codes 0 and 1" width="100%">

## How it works

Read binary change mask with optional null nodata cells; label 4/8-connected components; report area, bounding box and border contact for each island.

## Integration

### A single change that triggers review

Modify the passing example in memory. The original file stays intact.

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

Expected summary

```json
{
  "components": 2,
  "changed_pixels": 4,
  "small_pixels": 1,
  "small_fraction": 0.25
}
```

### CI check

After installation, use a passing fixture for the job and save the JSON for inspection. Replace the path with your input to enforce the same check.

```bash
changeislandlens examples/clean.json --json > report.json
```

## Input and output

mask rectangular nested arrays of 0,1,null; connectivity 4 or 8; min_pixels >=1; max_small_fraction 0..1.

The table describes [clean.json](examples/clean.json) and [flagged.json](examples/flagged.json). Counts in parentheses give collection sizes. A dash marks an omitted field.

| Input field | clean | flagged |
| --- | --- | --- |
| `mask` | array (3) | array (3) |
| `connectivity` | `4` | `4` |
| `min_pixels` | `2` | `2` |
| `max_small_fraction` | `0.3` | `0.1` |

The report contains `schema_version`, a boolean `ok`, measures in `summary` and supporting evidence in `details`.

| Summary field | clean | flagged |
| --- | --- | --- |
| `components` | `2` | `2` |
| `changed_pixels` | `4` | `4` |
| `small_pixels` | `1` | `1` |
| `small_fraction` | `0.25` | `0.25` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## CLI reference

```text
changeislandlens [-h] [--version] [--json] input
```

Use `--json` for structured output, `--version` for the installed version and `-h` for help.

| Exit | Meaning |
| ---: | --- |
| 0 | The input passed the configured check. |
| 1 | A valid input needs review. Inspect `details`. |
| 2 | Usage or input error. Read stderr before retrying. |

## Scope and limits

Pixel units only, no geographic area. Label 0 means background; null means unknown. No mask modification or truth claims.

## Development

The [workflow](.github/workflows/ci.yml) checks Python 3.11 and 3.12 on Linux, Windows and macOS. In a fresh environment, run these commands from the repository root in Bash.

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[Tests](tests/) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[Zero-Clause BSD (0BSD)](LICENSE)
