# CARYE-WSJ-WASBIEA v1.0 — Micro-Agent 55

**Community Affordable Rural Youth Water, Sanitation, Wastewater & Blue-Green Justice Employment Agent** *(Justice Innovation Edition — JPAIS Ecosystem)*

- **Operating Model:** Zero-Cost · Local-First · Synthetic-First · Evidence-Grounded · Human-Governed
- **Phase Status:** Phase 2 Complete (Local Synthetic Pilot & QA Verification) — **Not for external publication or live operational decisions without explicit human approval.**

## Contents
- `docs/`: 21 technical, legal-policy, privacy, provenance, and justice-gate specifications.
- `data/synthetic/`: 25 synthetic CSV tables (**4,732 synthetic rows**), `dataset_manifest.json`, and SQLite database (`carye_wsj_wasbiea_synthetic.db`).
- `data/reference/`: Verified official Indonesian statutory references (`verified_indonesian_wash_statutes.csv`) strictly separated from synthetic data.
- `data/schemas/`: SQLite DDL and JSON Schema definitions.
- `src/`: 14 modular Python packages covering Modules 1–18, synthetic data generation, and justice-gate validation.
- `notebooks/`: 8 structured Jupyter notebooks (`01` through `08`).
- `tests/`: Automated `pytest` suite (180+ checks spanning all 18 QA domains).
- `reports/`: Generated synthetic charts and Phase 2 QA summary.
- `publication/`: Release checklist, governance/ethics charter, and human approval log.

## Quick Verification
```bash
pytest -q
```
