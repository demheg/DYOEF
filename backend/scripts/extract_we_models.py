"""Extract equivalent-circuit parameters from the public WE LTspice library.

Reads WurthElektronik/LTspice-Library .lib files (sub/ directory of
https://github.com/WurthElektronik/LTspice-Library) and enriches
``src/emc_filter/data/components.json``:

- chokes (WE-CMB/WE-LF/WE-CMBNC ``CMB1``-style models): winding capacitance C1
- capacitors (WCAP-FTX2/WCAP-CSSA): ESR (Rser) and ESL (Lser)

Usage:
    python scripts/extract_we_models.py --lib-dir /path/to/LTspice-Library/sub

The script never invents values: a field is only written when the order code
matches a model in the library exactly.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "src/emc_filter/data/components.json"

SI = {"f": 1e-15, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "k": 1e3, "meg": 1e6, "g": 1e9}


def si(text: str) -> float:
    m = re.fullmatch(r"([0-9]*\.?[0-9]+(?:[eE][+-]?[0-9]+)?)([a-zA-Z]*)", text.strip())
    if not m:
        raise ValueError(f"not an SI value: {text!r}")
    return float(m.group(1)) * SI.get(m.group(2).lower(), 1.0)


def parse_choke_models(lib_path: Path) -> dict[str, dict[str, float]]:
    """order code -> {'inductance_h', 'winding_cap_f'} from CMB1-style models."""
    text = lib_path.read_text(errors="replace")
    models: dict[str, dict[str, float]] = {}
    for name, body in re.findall(r"\.subckt (\S+)\s+1 2 3 4\b(.*?)\.ends", text, re.S):
        m = re.search(r"(\d{9,11})", name)
        pm = re.search(r"PARAMS:(.*?)(?=\n[^+\s]|\Z)", body, re.S)
        # some models (WE-UCF) declare parameters with .param lines instead
        dotparams = dict(re.findall(r"^\.param\s+(\w+)\s*=\s*(\S+)", body, re.M | re.I))
        if m and (pm or dotparams):
            merged = dict(dotparams)
            if pm:
                merged.update(dict(re.findall(r"(\w+)=([0-9.eE+-]+[a-zA-Z]*)", pm.group(1))))
            params = {k.lower(): v for k, v in merged.items()}
            candidates = {k: si(v) for k, v in params.items() if k in ("l1", "l3", "l4")}
            if candidates:
                models[m.group(1)] = {
                    "inductance_candidates_h": candidates,
                    "winding_cap_f": si(params.get("c1", "0")),
                }
    return models


def parse_cap_models(lib_path: Path) -> dict[str, dict[str, float]]:
    """order code -> {'capacitance_f', 'esr_ohm', 'esl_h'} from Rser/Lser/C1 models."""
    text = lib_path.read_text(errors="replace")
    models: dict[str, dict[str, float]] = {}
    for name, body in re.findall(r"\.subckt (\S+)\s+1 2\s*\n(.*?)\.ends", text, re.S):
        m = re.search(r"(\d{12,13})", name)
        if not m:
            continue
        rser = re.search(r"Rser 1 3 (\S+)", body)
        lser = re.search(r"Lser 2 4 (\S+)", body)
        c1 = re.search(r"C1 3 4 (\S+)", body)
        if rser and lser and c1:
            models[m.group(1)] = {
                "capacitance_f": si(c1.group(1)),
                "esr_ohm": si(rser.group(1)),
                "esl_h": si(lser.group(1)),
            }
    return models


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--lib-dir", type=Path, required=True, help="sub/ dir of the WE LTspice library"
    )
    args = ap.parse_args()

    chokes: dict[str, dict[str, float]] = {}
    for lib in ("WE-CMB.lib", "WE-LF.lib", "WE-CMBNC.lib", "WE-UCF.lib"):
        chokes.update(parse_choke_models(args.lib_dir / lib))
    caps: dict[str, dict[str, float]] = {}
    for lib in ("WCAP-FTX2.lib", "WCAP-CSSA.lib", "WCAP-CSGP_50V.lib"):
        caps.update(parse_cap_models(args.lib_dir / lib))

    data = json.loads(DATA_FILE.read_text())
    updated = 0
    for item in data:
        oc = item.get("order_code")
        if not oc:
            continue
        if item["kind"] == "cmc" and oc in chokes:
            model = chokes[oc]
            nominal = item.get("inductance_h")
            if nominal:
                best = min(
                    model["inductance_candidates_h"].values(),
                    key=lambda v: abs(v - nominal) / nominal,
                )
                if abs(best - nominal) / nominal > 2.0:
                    print(f"WARNING: no model inductance near {nominal} H for {oc}; skipping")
                    continue
            item["winding_cap_f"] = model["winding_cap_f"]
            updated += 1
        elif item["kind"] == "capacitor" and oc in caps:
            model = caps[oc]
            item.setdefault("capacitance_f", model["capacitance_f"])
            item["esr_ohm"] = model["esr_ohm"]
            item["esl_h"] = model["esl_h"]
            updated += 1
    DATA_FILE.write_text(json.dumps(data, indent=2) + "\n")
    print(f"enriched {updated} entries in {DATA_FILE}")


if __name__ == "__main__":
    main()
