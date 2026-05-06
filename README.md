# DFT Output Parser Workflow Demo

## Overview

This project demonstrates a command-line computational chemistry workflow for parsing DFT / quantum chemistry output files and converting them into structured data formats.

The demo is designed as a practical, client-facing example of how raw computational chemistry outputs can be transformed into clean JSON and CSV tables for downstream analysis, reporting, machine learning datasets, or automated screening workflows.

## What This Demo Does

The workflow currently supports simplified ORCA-like and Gaussian-like output files and extracts:

- Program name
- Calculation status
- Final electronic energy
- HOMO energy
- LUMO energy
- HOMO-LUMO gap
- Number of SCF cycles
- Dipole moment
- Wall time / elapsed time when available
- Basic error flags

## Why This Is Useful

In real computational chemistry projects, raw output files are often large, inconsistent, and difficult to analyze manually. A parser workflow like this can be extended to support:

- ORCA output parsing
- Gaussian log parsing
- Psi4 output parsing
- NWChem output parsing
- xTB output parsing
- Batch extraction from hundreds or thousands of calculations
- Structured CSV / JSON output for screening and machine learning

## Project Structure

```text
dft-output-parser-workflow-demo/
│
├── README.md
├── requirements.txt
├── run_workflow.py
├── sample_data/
│   ├── orca/
│   │   ├── water_orca.out
│   │   └── methane_orca.out
│   └── gaussian/
│       ├── ethanol_gaussian.log
│       └── ammonia_gaussian.log
├── output/
│   └── parsed_results.csv
├── docs/
│   ├── workflow_design.md
│   └── extension_plan.md
└── tests/
    └── test_parser.py
```

## Installation

```bash
pip install -r requirements.txt
```

This demo only requires standard Python packages plus pandas.

## Usage

Parse all example output files:

```bash
python run_workflow.py --input sample_data --output output/parsed_results.csv
```

Generate both CSV and JSON:

```bash
python run_workflow.py --input sample_data --output output/parsed_results.csv --json output/parsed_results.json
```

## Example CSV Output

| file | program | status | final_energy_hartree | homo_ev | lumo_ev | gap_ev | scf_cycles | dipole_debye |
|---|---|---|---:|---:|---:|---:|---:|---:|
| water_orca.out | ORCA | normal_termination | -76.39012345 | -12.45 | 1.23 | 13.68 | 8 | 1.85 |
| ethanol_gaussian.log | Gaussian | normal_termination | -154.09876543 | -10.21 | 0.85 | 11.06 | 10 | 1.69 |

## Design Philosophy

This demo is intentionally small but production-oriented:

- Command-line execution
- Recursive batch processing
- Regex-based parsers
- Structured CSV / JSON export
- Simple error handling
- Extensible parser design
- Ready to adapt to real ORCA / Gaussian / Psi4 / xTB output formats

## Potential Client Use Cases

- Convert quantum chemistry outputs into machine-learning-ready tables
- Build an automated DFT screening data pipeline
- Extract energies and electronic descriptors from large calculation batches
- Validate calculation status and detect failed jobs
- Prepare structured datasets from historical computational chemistry results

## Notes

The sample output files included here are simplified demonstration files, not full production ORCA or Gaussian outputs. The parser architecture is designed so that real-output patterns can be added quickly once representative client files are available.

## Author Profile

Computational chemistry workflow specialist with experience in DFT calculations, electronic-structure analysis, molecular modeling, and Python-assisted scientific data processing.
