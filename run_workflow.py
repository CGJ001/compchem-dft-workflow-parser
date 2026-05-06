#!/usr/bin/env python3
"""
DFT Output Parser Workflow Demo

This script recursively scans a folder for simplified ORCA-like and Gaussian-like
quantum chemistry output files, extracts key computational chemistry properties,
and writes structured CSV / JSON outputs.

Example:
    python run_workflow.py --input sample_data --output output/parsed_results.csv
    python run_workflow.py --input sample_data --output output/parsed_results.csv --json output/parsed_results.json
"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Iterable, Optional

import pandas as pd


@dataclass
class ParsedResult:
    file: str
    program: str
    status: str
    final_energy_hartree: Optional[float] = None
    homo_ev: Optional[float] = None
    lumo_ev: Optional[float] = None
    gap_ev: Optional[float] = None
    scf_cycles: Optional[int] = None
    dipole_debye: Optional[float] = None
    wall_time: Optional[str] = None
    error_message: Optional[str] = None


def read_text(path: Path) -> str:
    """Read a text file robustly."""
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except Exception as exc:
        raise RuntimeError(f"Could not read {path}: {exc}") from exc


def detect_program(text: str, path: Path) -> str:
    """Detect the likely quantum chemistry program."""
    lower_name = path.name.lower()
    if "orca" in text.lower() or lower_name.endswith(".out"):
        return "ORCA"
    if "gaussian" in text.lower() or lower_name.endswith(".log"):
        return "Gaussian"
    return "Unknown"


def first_float(pattern: str, text: str) -> Optional[float]:
    match = re.search(pattern, text, flags=re.IGNORECASE | re.MULTILINE)
    return float(match.group(1)) if match else None


def first_int(pattern: str, text: str) -> Optional[int]:
    match = re.search(pattern, text, flags=re.IGNORECASE | re.MULTILINE)
    return int(match.group(1)) if match else None


def first_str(pattern: str, text: str) -> Optional[str]:
    match = re.search(pattern, text, flags=re.IGNORECASE | re.MULTILINE)
    return match.group(1).strip() if match else None


def detect_status(text: str) -> tuple[str, Optional[str]]:
    """Detect whether the calculation appears to have finished normally."""
    lower = text.lower()

    normal_markers = [
        "normal termination",
        "orca terminated normally",
        "calculation completed",
    ]

    error_markers = [
        "error termination",
        "segmentation fault",
        "scf not converged",
        "failed to converge",
        "aborting",
    ]

    for marker in error_markers:
        if marker in lower:
            return "failed", marker

    for marker in normal_markers:
        if marker in lower:
            return "normal_termination", None

    return "unknown", "No normal termination marker found"


def parse_orca(text: str, path: Path) -> ParsedResult:
    status, error = detect_status(text)

    final_energy = first_float(
        r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)",
        text,
    )
    homo = first_float(r"HOMO\s+ENERGY\s*\(eV\)\s*[:=]\s*(-?\d+\.\d+)", text)
    lumo = first_float(r"LUMO\s+ENERGY\s*\(eV\)\s*[:=]\s*(-?\d+\.\d+)", text)
    gap = first_float(r"HOMO-LUMO\s+GAP\s*\(eV\)\s*[:=]\s*(-?\d+\.\d+)", text)
    scf = first_int(r"SCF\s+CYCLES\s*[:=]\s*(\d+)", text)
    dipole = first_float(r"TOTAL\s+DIPOLE\s+MOMENT\s*\(Debye\)\s*[:=]\s*(-?\d+\.\d+)", text)
    wall_time = first_str(r"TOTAL\s+RUN\s+TIME\s*[:=]\s*(.+)", text)

    if gap is None and homo is not None and lumo is not None:
        gap = round(lumo - homo, 6)

    return ParsedResult(
        file=str(path),
        program="ORCA",
        status=status,
        final_energy_hartree=final_energy,
        homo_ev=homo,
        lumo_ev=lumo,
        gap_ev=gap,
        scf_cycles=scf,
        dipole_debye=dipole,
        wall_time=wall_time,
        error_message=error,
    )


def parse_gaussian(text: str, path: Path) -> ParsedResult:
    status, error = detect_status(text)

    # Supports simplified demo lines and common Gaussian-like SCF Done lines.
    final_energy = first_float(
        r"SCF Done:\s+E\([^)]*\)\s*=\s*(-?\d+\.\d+)",
        text,
    )
    if final_energy is None:
        final_energy = first_float(r"FINAL ENERGY\s*\(Hartree\)\s*[:=]\s*(-?\d+\.\d+)", text)

    homo = first_float(r"HOMO\s+ENERGY\s*\(eV\)\s*[:=]\s*(-?\d+\.\d+)", text)
    lumo = first_float(r"LUMO\s+ENERGY\s*\(eV\)\s*[:=]\s*(-?\d+\.\d+)", text)
    gap = first_float(r"HOMO-LUMO\s+GAP\s*\(eV\)\s*[:=]\s*(-?\d+\.\d+)", text)
    scf = first_int(r"SCF\s+CYCLES\s*[:=]\s*(\d+)", text)
    dipole = first_float(r"DIPOLE\s+MOMENT\s*\(Debye\)\s*[:=]\s*(-?\d+\.\d+)", text)
    wall_time = first_str(r"ELAPSED\s+TIME\s*[:=]\s*(.+)", text)

    if gap is None and homo is not None and lumo is not None:
        gap = round(lumo - homo, 6)

    return ParsedResult(
        file=str(path),
        program="Gaussian",
        status=status,
        final_energy_hartree=final_energy,
        homo_ev=homo,
        lumo_ev=lumo,
        gap_ev=gap,
        scf_cycles=scf,
        dipole_debye=dipole,
        wall_time=wall_time,
        error_message=error,
    )


def parse_file(path: Path) -> ParsedResult:
    text = read_text(path)
    program = detect_program(text, path)

    if program == "ORCA":
        return parse_orca(text, path)
    if program == "Gaussian":
        return parse_gaussian(text, path)

    status, error = detect_status(text)
    return ParsedResult(
        file=str(path),
        program="Unknown",
        status=status,
        error_message=error or "Unsupported file type",
    )


def discover_files(input_path: Path) -> Iterable[Path]:
    """Find likely quantum chemistry output files recursively."""
    patterns = ["*.out", "*.log", "*.txt"]
    for pattern in patterns:
        yield from input_path.rglob(pattern)


def run_workflow(input_dir: Path, output_csv: Path, output_json: Optional[Path] = None) -> pd.DataFrame:
    files = sorted(set(discover_files(input_dir)))
    results = [parse_file(path) for path in files]

    rows = [asdict(result) for result in results]
    df = pd.DataFrame(rows)

    output_csv.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_csv, index=False)

    if output_json:
        output_json.parent.mkdir(parents=True, exist_ok=True)
        output_json.write_text(json.dumps(rows, indent=2), encoding="utf-8")

    return df


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Parse DFT output files into structured CSV/JSON data.")
    parser.add_argument("--input", required=True, help="Input directory containing output files.")
    parser.add_argument("--output", required=True, help="Output CSV file path.")
    parser.add_argument("--json", default=None, help="Optional output JSON file path.")
    return parser


def main() -> None:
    parser = build_arg_parser()
    args = parser.parse_args()

    input_dir = Path(args.input)
    output_csv = Path(args.output)
    output_json = Path(args.json) if args.json else None

    if not input_dir.exists():
        raise FileNotFoundError(f"Input directory does not exist: {input_dir}")

    df = run_workflow(input_dir, output_csv, output_json)

    print(f"Processed {len(df)} files.")
    print(f"CSV output saved to: {output_csv}")
    if output_json:
        print(f"JSON output saved to: {output_json}")


if __name__ == "__main__":
    main()
