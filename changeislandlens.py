"""Measure small isolated changes, spatial extent and raster-edge contacts."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

__version__ = "0.1.0"


def num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("expected finite number")
    return float(value)


def integer(value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ValueError(f"expected integer between {lo} and {hi}")
    return value


def rows(data, key):
    value = data[key]
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{key} must be a list of objects")
    return value


def report(ok, summary, details):
    return {"schema_version": 1, "ok": bool(ok), "summary": summary, "details": details}


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


PROJECT = "ChangeIslandLens"
TAGLINE = "Measure small isolated changes, spatial extent and raster-edge contacts."


def _edge_contacts(mask, labels, parts, limit):
    """Count exposed pixel sides. A corner contact contributes zero length."""
    cap = num(limit)
    if not 0 <= cap <= 1:
        raise ValueError("max_uncertain_edge_fraction must be in [0,1]")
    h, w = len(mask), len(mask[0])
    for part in parts:
        part["edges"] = {"background": 0, "nodata": 0, "outside": 0}
    for y, row in enumerate(labels):
        for x, label in enumerate(row):
            if not label:
                continue
            sides = parts[label - 1]["edges"]
            for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if not (0 <= yy < h and 0 <= xx < w):
                    sides["outside"] += 1
                elif mask[yy][xx] is None:
                    sides["nodata"] += 1
                elif mask[yy][xx] == 0:
                    sides["background"] += 1
    flagged = 0
    for part in parts:
        sides = part["edges"]
        fraction = (sides["nodata"] + sides["outside"]) / sum(sides.values())
        part["uncertain_edge_fraction"] = fraction
        if fraction > cap:
            flagged += 1
    return flagged


def analyze(data, base_dir):
    a = data["mask"]
    conn = integer(data["connectivity"], 4, 8)
    minimum = integer(data["min_pixels"], 1, 10**9)
    cap = num(data["max_small_fraction"])
    if (
        conn not in (4, 8)
        or not 0 <= cap <= 1
        or not isinstance(a, list)
        or not a
        or not isinstance(a[0], list)
        or not a[0]
        or any(
            not isinstance(r, list)
            or len(r) != len(a[0])
            or any(v is not None and (type(v) is not int or v not in (0, 1)) for v in r)
            for r in a
        )
    ):
        raise ValueError("invalid mask/policy")
    h, w = len(a), len(a[0])
    if h * w > 1000000:
        raise ValueError("grid too large")
    labels = [[None if v is None else 0 for v in row] for row in a]
    parts = []
    offsets = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    if conn == 8:
        offsets += [(-1, -1), (-1, 1), (1, -1), (1, 1)]
    for r in range(h):
        for c in range(w):
            if a[r][c] != 1 or labels[r][c]:
                continue
            k = len(parts) + 1
            stack = [(r, c)]
            labels[r][c] = k
            count = 0
            top = bottom = r
            left = right = c
            while stack:
                y, x = stack.pop()
                count += 1
                top = min(top, y)
                bottom = max(bottom, y)
                left = min(left, x)
                right = max(right, x)
                for dy, dx in offsets:
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < h and 0 <= xx < w and a[yy][xx] == 1 and labels[yy][xx] == 0:
                        labels[yy][xx] = k
                        stack.append((yy, xx))
            parts.append(
                {
                    "id": k,
                    "pixels": count,
                    "bbox": [top, left, bottom + 1, right + 1],
                    "touches_edge": top == 0 or left == 0 or bottom == h - 1 or right == w - 1,
                }
            )
    total = sum(r["pixels"] for r in parts)
    small = sum(r["pixels"] for r in parts if r["pixels"] < minimum)
    frac = small / total if total else 0
    result = report(
        frac <= cap,
        {
            "components": len(parts),
            "changed_pixels": total,
            "small_pixels": small,
            "small_fraction": frac,
        },
        {"components": parts, "labels": labels},
    )

    if "max_uncertain_edge_fraction" in data:
        count = _edge_contacts(a, labels, parts, data["max_uncertain_edge_fraction"])
        result["summary"]["uncertain_components"] = count
        result["ok"] = result["ok"] and count == 0
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=TAGLINE)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON input")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON")
    ns = parser.parse_args(argv)
    try:
        data = json.loads(
            ns.input.read_text(encoding="utf-8"),
            object_pairs_hook=_object,
            parse_constant=_constant,
        )
        if not isinstance(data, dict):
            raise ValueError("input must be JSON object")
        result = analyze(data, ns.input.parent)
        rendered = json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2)
    except (ValueError, KeyError, TypeError, OverflowError, OSError, RecursionError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    if ns.json:
        print(rendered)
    else:
        print(f"{PROJECT}  |  {'PASS' if result['ok'] else 'REVIEW'}")
        for key, val in result["summary"].items():
            print(f"  {key:<26} {val}")
        print("  use --json for diagnostic details")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
