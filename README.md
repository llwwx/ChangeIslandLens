<div align="center">

<img src="assets/banner.svg" alt="ChangeIslandLens · Three uncertain edges surround the lower-right pixel" width="100%">

**Find small change regions and distinguish known background from missing pixels and raster boundaries.**

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/ChangeIslandLens/actions/workflows/ci.yml)

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

</div>

One noisy pixel can also be the visible tip of a larger change. Inspect **what borders the patch** before discarding it by size.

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

<img src="assets/demo.svg" alt="open_boundary.json · ChangeIslandLens terminal output and exit 1" width="100%">

## Why ChangeIslandLens?

- Diagonal contact changes connectivity.
- Tiny islands dominate the mask.
- Unknown cells are mistaken for background.

<img src="assets/concept.svg" alt="Three uncertain edges surround the lower-right pixel" width="100%">

The left neighbor is known background. The top neighbor is missing. The right and bottom edges lie outside the raster. Only one side confirms a boundary.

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

## How it works

Label each connected island of changed pixels and report its size, contact with the grid edge and bounding box `[top, left, bottom, right]` with exclusive bottom and right bounds. Divide the number of changed pixels in islands smaller than `min_pixels` by all changed pixels. The fraction is zero if no pixels changed.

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

Use a nonempty rectangular `mask` of at most 1,000,000 cells. Integers `1` and `0` mean change and background, and `null` means unknown. Choose `connectivity` of 4 or 8, integer `min_pixels` from 1 to 10⁹ and `max_small_fraction` in [0, 1].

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

Counts are in pixels. Converting them to ground area requires spatial metadata. The audit leaves the mask unchanged and cannot establish whether a detected change is real.

## Development

<img src="assets/badges.svg" alt="Python 3.11+, no dependencies, v0.1.0, Ruff 0.17.8, 0BSD" height="22">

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
