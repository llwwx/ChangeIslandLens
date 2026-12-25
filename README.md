# ChangeIslandLens

**Measure small isolated changes, spatial extent and raster-edge contacts.**

![Actual fixture results](assets/demo.svg)

[中文说明](README.zh-CN.md) · [Input examples](examples/) · [Tests](tests/) · [License](LICENSE)

## Why

Read binary change mask with optional null nodata cells; label 4/8-connected components; report area, bounding box and border contact for each island.

## Quick start

Python 3.11+, no runtime dependencies, GPU, API keys, or network calls.

```bash
python -m pip install .
changeislandlens examples/clean.json
changeislandlens examples/flagged.json --json
```

Or run without installing: `python changeislandlens.py examples/clean.json`.

## Input contract

mask rectangular nested arrays of 0,1,null; connectivity 4 or 8; min_pixels >=1; max_small_fraction 0..1. See [clean](examples/clean.json) and [flagged](examples/flagged.json).
The analysis API returns a JSON-serializable report with `schema_version`, `ok`, `summary`, and `details`.

```python
import json
from pathlib import Path
from changeislandlens import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## Real outputs (synthetic inputs)

### Clean fixture

```text
components: 2
changed_pixels: 4
small_pixels: 1
small_fraction: 0.25
exit: 0
```
### Flagged fixture

```text
components: 2
changed_pixels: 4
small_pixels: 1
small_fraction: 0.25
exit: 1
```


Exit codes: **0** means policy passed, **1** means valid input flagged a policy failure, **2** means invalid input.
Use `--json` for automation; reports are also committed in `examples/`.

## Limits

Pixel units only, no geographic area. Label 0 means background; null means unknown. No mask modification or truth claims.

## Development

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

The workflow tests Linux, Windows, and macOS after installing a built wheel. See [CONTRIBUTING](CONTRIBUTING.md).
No remote services or physical devices are required. Licensed 0BSD.
