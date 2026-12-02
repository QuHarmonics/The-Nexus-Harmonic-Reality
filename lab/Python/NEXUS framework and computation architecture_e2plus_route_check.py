#!/usr/bin/env python3
"""Reproduce the sealed NEXUS E(2_1+) route check from NNDC ENSDF.

Primary pass: all adopted first-2+ levels returned by the query, including tentative
J^pi assignments exactly as returned by ENSDF. Sensitivity pass: exclude rows whose
spin/parity string contains '('; this is not a replacement for the primary pass.

No third-party Python packages are required. The script fetches data live from NNDC.
It writes the selected even-even table, a JSON result ledger, and a text report in the
chosen output directory (default: current directory).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

BASE_URL = "https://www.nndc.bnl.gov/ensdf-api/levels"
QUERY = {
    "document-type": "adopted",
    "spin-parity": "2+",
    "excited-state-index": "1",
    "limit": "2000",
    "fields": (
        "id,datasetSummary.z,datasetSummary.n,datasetSummary.a,energy.value,"
        "spinParity.stringRepresentation,levelIndex"
    ),
}
# Carry forward the tested ranges of the mass route; only the readout changes to E(2_1+).
AXES = {"N": (6, 140), "Z": (6, 96)}
TOP_K = 6


def fetch_records() -> tuple[dict[str, Any], list[dict[str, Any]], str]:
    url = BASE_URL + "?" + urllib.parse.urlencode(QUERY)
    req = urllib.request.Request(url, headers={"User-Agent": "NEXUS-E2-route-check/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=45) as response:
            payload = json.load(response)
            final_url = response.geturl()
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Could not fetch NNDC ENSDF API data: {exc}") from exc

    rows = list(payload.get("results", []))
    next_url = payload.get("meta", {}).get("next")
    # API query limit is larger than the observed total. Follow pagination if the source changes.
    while next_url:
        req = urllib.request.Request(next_url, headers={"User-Agent": "NEXUS-E2-route-check/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=45) as response:
                part = json.load(response)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"Could not fetch next ENSDF page: {exc}") from exc
        rows.extend(part.get("results", []))
        next_url = part.get("meta", {}).get("next")
    return payload.get("meta", {}), rows, final_url


def even_even_positive(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    chosen: list[dict[str, Any]] = []
    for row in rows:
        ds = row.get("datasetSummary") or {}
        energy = (row.get("energy") or {}).get("value")
        z, n = ds.get("z"), ds.get("n")
        if isinstance(z, int) and isinstance(n, int) and z % 2 == 0 and n % 2 == 0:
            if isinstance(energy, (int, float)) and math.isfinite(float(energy)) and energy > 0:
                chosen.append(row)
    return chosen


def coord_key(row: dict[str, Any]) -> tuple[int, int]:
    ds = row["datasetSummary"]
    return int(ds["z"]), int(ds["n"])


def unique_coordinates(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], int]:
    by_coord: dict[tuple[int, int], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_coord[coord_key(row)].append(row)
    duplicates = sum(1 for group in by_coord.values() if len(group) > 1)
    # Ambiguous duplicate coordinates are left out rather than choosing one post hoc.
    unique = [group[0] for group in by_coord.values() if len(group) == 1]
    return unique, duplicates


def floor_value(n: int) -> int:
    return sum((k + 1) * (k + 2) for k in range(n + 1))


def provider_registry(max_x: int) -> dict[int, list[str]]:
    """Generate the uncut Floor/Intruder rules only as far as needed for this data window."""
    registry: dict[int, list[str]] = defaultdict(list)
    n = 0
    while True:
        f = floor_value(n)
        intruder = f + 2 * n + 4
        if f <= max_x:
            registry[f].append(f"Floor({n})")
        if intruder <= max_x:
            registry[intruder].append(f"Intruder({n})")
        if f > max_x and intruder > max_x:
            break
        n += 1
    return dict(registry)


def ownership(x: int, registry: dict[int, list[str]]) -> tuple[str, list[str]]:
    owners = registry.get(x, [])
    if len(owners) == 1:
        return "BOUND", owners
    if len(owners) > 1:
        return "AMBIGUOUS", owners
    return "UNBOUND", []


def analyze_axis(rows: list[dict[str, Any]], axis: str, lo: int, hi: int) -> dict[str, Any]:
    energy: dict[tuple[int, int], float] = {}
    z_values: set[int] = set()
    n_values: set[int] = set()
    for row in rows:
        z, n = coord_key(row)
        energy[(z, n)] = float(row["energy"]["value"])
        z_values.add(z)
        n_values.add(n)

    fixed_values = sorted(z_values if axis == "N" else n_values)
    registry = provider_registry(hi)
    slots: list[dict[str, Any]] = []
    peaks: list[dict[str, Any]] = []

    for x in range(lo, hi + 1, 2):
        triples: list[tuple[float, float, float]] = []
        for fixed in fixed_values:
            if axis == "N":
                vals = (energy.get((fixed, x - 2)), energy.get((fixed, x)), energy.get((fixed, x + 2)))
            else:
                vals = (energy.get((x - 2, fixed)), energy.get((x, fixed)), energy.get((x + 2, fixed)))
            if all(v is not None and v > 0 for v in vals):
                left, center, right = (math.log(float(v)) for v in vals)
                triples.append((left, center, right))
        # No matched chain means UNLINKED, not an imputed score.
        if not triples:
            continue
        contrasts = [c - (l + r) / 2 for l, c, r in triples]
        m = statistics.median(contrasts)
        med_left = statistics.median(t[0] for t in triples)
        med_center = statistics.median(t[1] for t in triples)
        med_right = statistics.median(t[2] for t in triples)
        is_peak = m > 0 and med_center > med_left and med_center > med_right
        status, owners = ownership(x, registry)
        record = {
            "x": x,
            "M": m,
            "matched_chains": len(triples),
            "median_ln_left": med_left,
            "median_ln_center": med_center,
            "median_ln_right": med_right,
            "peak": is_peak,
            "owner_status": status,
            "owners": owners,
        }
        slots.append(record)
        if is_peak:
            peaks.append(record)

    peaks.sort(key=lambda r: (-r["M"], r["x"]))
    top = peaks[:TOP_K]
    bound_slots = sum(1 for s in slots if ownership(s["x"], registry)[0] == "BOUND")
    valid_slots = len(slots)
    exact_p = (
        math.comb(bound_slots, TOP_K) / math.comb(valid_slots, TOP_K)
        if valid_slots >= TOP_K and bound_slots >= TOP_K
        else 0.0 if valid_slots >= TOP_K else None
    )

    provider_rows = []
    for x, owners in sorted(registry.items()):
        if x < lo or x > hi:
            continue
        score = next((s for s in slots if s["x"] == x), None)
        provider_rows.append({
            "x": x,
            "provider": owners[0] if len(owners) == 1 else owners,
            "data_status": "LINKED" if score is not None else "UNLINKED",
            "M": score["M"] if score is not None else None,
            "sign_M": ("POSITIVE" if score["M"] > 0 else "NEGATIVE" if score["M"] < 0 else "ZERO") if score else "UNLINKED",
            "peak": bool(score["peak"]) if score else False,
            "matched_chains": score["matched_chains"] if score else 0,
        })

    return {
        "axis": axis,
        "tested_range": [lo, hi],
        "evaluable_slots": valid_slots,
        "peak_count": len(peaks),
        "provider_bound_slots": bound_slots,
        "exact_random_6_set_probability_all_bound": exact_p,
        "top_6": top,
        "L1_all_top_six_bound": len(top) == TOP_K and all(p["owner_status"] == "BOUND" for p in top),
        "provider_status_in_tested_range": provider_rows,
        "all_peaks_ranked": peaks,
    }


def csv_record(row: dict[str, Any]) -> dict[str, Any]:
    ds = row.get("datasetSummary") or {}
    return {
        "ensdf_level_id": row.get("id"),
        "Z": ds.get("z"),
        "N": ds.get("n"),
        "A": ds.get("a"),
        "E2_1_keV": (row.get("energy") or {}).get("value"),
        "spin_parity_string": (row.get("spinParity") or {}).get("stringRepresentation"),
        "level_index": row.get("levelIndex"),
    }


def run(output_dir: Path) -> dict[str, Any]:
    meta, api_rows, final_url = fetch_records()
    ee_rows = even_even_positive(api_rows)
    unique_rows, duplicate_coordinates = unique_coordinates(ee_rows)
    if not unique_rows:
        raise RuntimeError("The ENSDF response contained no unique positive-energy even-even rows.")

    # The inclusive selection is the primary v2 test. Do not impute missing levels.
    primary_n = analyze_axis(unique_rows, "N", *AXES["N"])
    primary_z = analyze_axis(unique_rows, "Z", *AXES["Z"])

    # Non-primary sensitivity check: exclude parenthesized/tentative J^pi strings only.
    firm_rows = [
        r for r in unique_rows
        if "(" not in str((r.get("spinParity") or {}).get("stringRepresentation", ""))
    ]
    firm_n = analyze_axis(firm_rows, "N", *AXES["N"])
    firm_z = analyze_axis(firm_rows, "Z", *AXES["Z"])

    output_dir.mkdir(parents=True, exist_ok=True)
    data_path = output_dir / "e2plus_ensdf_even_even.csv"
    with data_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(csv_record(unique_rows[0]).keys()))
        writer.writeheader()
        writer.writerows(csv_record(r) for r in sorted(unique_rows, key=coord_key))

    result = {
        "title": "NEXUS v2 E(2_1+) route test",
        "retrieved_utc": datetime.now(timezone.utc).isoformat(),
        "source": "NNDC ENSDF API /levels endpoint; adopted levels with spin-parity 2+ and excited-state-index=1",
        "request_url": final_url,
        "source_query_meta": meta,
        "record_counts": {
            "api_records": len(api_rows),
            "even_even_positive_energy_rows_before_duplicate_filter": len(ee_rows),
            "unique_even_even_coordinates": len(unique_rows),
            "duplicate_coordinates_excluded": duplicate_coordinates,
            "firm_unparenthesized_even_even_rows": len(firm_rows),
            "parenthesized_even_even_rows_excluded_in_sensitivity": len(unique_rows) - len(firm_rows),
        },
        "sealed_route_v2": {
            "seal": "09878d799d0682df54ed6c1e63dc37c89993793e62a36b0cc10661a0e57a9611",
            "floor": "sum((k+1)*(k+2) for k=0..n)",
            "intruder": "Floor(n)+2*n+4",
            "contrast": "median over matched chains of ln(E[x])-(ln(E[x-2])+ln(E[x+2]))/2",
            "peak": "M(x)>0 and median lnE(center) > median lnE(left) and median lnE(right)",
            "missing": "UNLINKED; no imputation",
            "success": "top six peaks on each axis all have exactly one provider",
        },
        "primary_inclusive_assignments": {"N": primary_n, "Z": primary_z,
            "L1_both_axes_pass": primary_n["L1_all_top_six_bound"] and primary_z["L1_all_top_six_bound"]},
        "sensitivity_unparenthesized_assignments_only": {"N": firm_n, "Z": firm_z,
            "L1_both_axes_pass": firm_n["L1_all_top_six_bound"] and firm_z["L1_all_top_six_bound"]},
        "interpretive_boundary": "This tests the sealed address/ownership criterion on the specified ENSDF readout. It does not independently derive Floor/Intruder physics from first principles.",
    }
    result_path = output_dir / "e2plus_route_results.json"
    result_path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    report_path = output_dir / "e2plus_route_check_output.txt"
    report_path.write_text(render_report(result), encoding="utf-8")
    print(report_path.read_text(encoding="utf-8"))
    print(f"Wrote: {data_path}\nWrote: {result_path}\nWrote: {report_path}")
    return result


def render_axis(label: str, result: dict[str, Any]) -> list[str]:
    out = [
        f"{label}: tested range {result['tested_range'][0]}..{result['tested_range'][1]}, "
        f"{result['evaluable_slots']} evaluable slots, {result['peak_count']} peaks, "
        f"{result['provider_bound_slots']} provider-bound slots",
        f"  Exact chance a random 6-set of evaluable slots is all bound: "
        f"{result['exact_random_6_set_probability_all_bound']:.8g}",
        f"  L1 all top six bound: {result['L1_all_top_six_bound']}",
        "  Rank  x    M(x)      matched chains  status     owner",
    ]
    for rank, p in enumerate(result["top_6"], 1):
        owner = ",".join(p["owners"]) if p["owners"] else "—"
        out.append(f"  {rank:>4} {p['x']:>3} {p['M']:>10.6f} {p['matched_chains']:>15}  {p['owner_status']:<10} {owner}")
    out.append("  Provider readout in tested range: x | provider | M sign | peak | linked chains")
    for p in result["provider_status_in_tested_range"]:
        owner = ",".join(p["provider"]) if isinstance(p["provider"], list) else p["provider"]
        out.append(f"    {p['x']:>3} | {owner:<12} | {p['sign_M']:<8} | {str(p['peak']):<5} | {p['matched_chains']}")
    return out


def render_report(result: dict[str, Any]) -> str:
    counts = result["record_counts"]
    lines = [
        result["title"],
        f"Retrieved UTC: {result['retrieved_utc']}",
        f"Source: {result['source']}",
        f"ENSDF API records returned: {counts['api_records']}",
        f"Positive-energy even-even rows: {counts['even_even_positive_energy_rows_before_duplicate_filter']}",
        f"Unique even-even coordinates: {counts['unique_even_even_coordinates']}",
        f"Duplicate coordinate groups excluded: {counts['duplicate_coordinates_excluded']}",
        f"Unparenthesized (firm-string) rows in sensitivity: {counts['firm_unparenthesized_even_even_rows']}",
        f"Parenthesized rows excluded in sensitivity: {counts['parenthesized_even_even_rows_excluded_in_sensitivity']}",
        "",
        "PRIMARY: all assignments returned by the sealed ENSDF query (including tentative strings)",
    ]
    lines += render_axis("NEUTRON AXIS", result["primary_inclusive_assignments"]["N"])
    lines.append("")
    lines += render_axis("PROTON AXIS", result["primary_inclusive_assignments"]["Z"])
    lines += ["", f"PRIMARY L1 BOTH AXES PASS: {result['primary_inclusive_assignments']['L1_both_axes_pass']}", "",
              "SENSITIVITY: exclude rows whose J^pi string contains '('; same statistic and success criterion"]
    for axis in ("N", "Z"):
        r = result["sensitivity_unparenthesized_assignments_only"][axis]
        lines.append(f"{axis}: {r['validSlots'] if 'validSlots' in r else r['evaluable_slots']} evaluable slots; top six:")
        for rank, p in enumerate(r["top_6"], 1):
            owner = ",".join(p["owners"]) if p["owners"] else "—"
            lines.append(f"  {rank}. {axis}={p['x']}, M={p['M']:.6f}, chains={p['matched_chains']}, {p['owner_status']} {owner}")
        lines.append(f"  L1 pass: {r['L1_all_top_six_bound']}; exact all-bound control p={r['exact_random_6_set_probability_all_bound']:.8g}")
    lines += ["", f"SENSITIVITY L1 BOTH AXES PASS: {result['sensitivity_unparenthesized_assignments_only']['L1_both_axes_pass']}", "",
              "Interpretive boundary: this is a landing/ownership result for the sealed route and this readout; it does not by itself derive the physical Floor/Intruder mechanism.", ""]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path.cwd(), help="where CSV, JSON, and report files are written")
    args = parser.parse_args()
    try:
        run(args.output_dir)
    except Exception as exc:  # Keep failure explicit; never treat failed linkage as a landing.
        print(f"ERROR: route was not linked: {exc}", file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
