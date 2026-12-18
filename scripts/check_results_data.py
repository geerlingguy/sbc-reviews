#!/usr/bin/env python3
"""Validate the per-board results data in web/data/results/.

Each board file must contain the fields the site templates render
(web/layouts/partials/result_table.html and comparison.html). template.yml
is a documentation example and is skipped.
"""
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("check-results-data: PyYAML is not installed; cannot check results data.",
          file=sys.stderr)
    sys.exit(1)

# Fields the templates render unconditionally. Top-level keys must be present;
# groups must be mappings with the listed sub-fields. A missing key leaves a
# table cell (or the row's ordering) blank.
REQUIRED_TOP = ["name", "link", "year", "arch", "issue_date", "hpl_gflops"]
REQUIRED_GROUPS = {
    "geekbench_6": ["single", "multi"],
    "power_watts": ["idle", "stress"],
    "network_mbps": ["primary", "wifi"],
    "gpu": ["glmark2", "vkmark"],
    "phoronix": ["encode_mp3_sec", "x264_1080p_fps", "x264_4k_fps",
                 "phpbench", "linux_recompile_sec"],
}


def main():
    results_dir = Path(__file__).resolve().parent.parent / "web" / "data" / "results"
    if not results_dir.is_dir():
        # Per-board results data not split out yet (see the results refactor);
        # nothing to check.
        print("check-results-data: web/data/results/ does not exist; nothing to check.")
        return 0
    files = sorted(p for p in results_dir.glob("*.yml") if p.name != "template.yml")
    if not files:
        print("check-results-data: no board files in web/data/results/; nothing to check.")
        return 0
    errors = []
    for path in files:
        rel = f"web/data/results/{path.name}"
        try:
            data = yaml.safe_load(path.read_text())
        except yaml.YAMLError as e:
            errors.append(f"{rel}: invalid YAML ({e})")
            continue
        if not isinstance(data, dict):
            errors.append(f"{rel}: must be a YAML mapping")
            continue
        for field in REQUIRED_TOP:
            if field not in data:
                errors.append(f"{rel}: missing required field '{field}'")
        for group, subfields in REQUIRED_GROUPS.items():
            value = data.get(group)
            if not isinstance(value, dict):
                errors.append(f"{rel}: missing required field '{group}'")
                continue
            for sub in subfields:
                if sub not in value:
                    errors.append(f"{rel}: missing required field '{group}.{sub}'")
    if errors:
        print("check-results-data: validation failed:", file=sys.stderr)
        for e in errors:
            print(f"  {e}", file=sys.stderr)
        return 1
    print(f"check-results-data: OK ({len(files)} board files valid).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
