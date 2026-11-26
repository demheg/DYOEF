# Design Your EMC Filter

A design tool for the Würth Elektronik **Design Kit 744998 "Design Your
EMC-Filter"**. Pick one of the kit's evaluation boards, populate its component
slots with the kit's chokes and capacitors (dropdowns grouped by product
series, or click the schematic), and immediately see differential **and**
common mode insertion loss plus input impedance for your operating conditions.
Views: interactive schematic, official board photo and a parametric 3D board
render. Export to LTspice/QSPICE/ngspice (genuine WE models), KiCad (genuine WE
footprints), or a **PDF design summary** (conditions, board photo, vector
schematic, DM+CM chart, board render, BOM) for your WE sales contact.

> The evaluation boards are for test and evaluation purposes only and must not
> be installed in the final application.

## Repository layout

```
backend/            FastAPI + numpy backend (filter engine, exports)
  src/emc_filter/
    core/engine.py        nodal AC solver (modified nodal analysis)
    core/components.py    component library (EC models, data/components.json)
    core/boards.py        hardcoded slot topology per board design
    core/simulate.py      DM/CM insertion loss + input impedance sweep
    export/spice.py       LTspice / QSPICE / ngspice netlist export
    export/kicad.py       KiCad 7+ project bundle export
    export/summary.py     markdown design summary
    api/app.py            REST API
  scripts/extract_we_models.py   enriches component data from the public
                                 WurthElektronik/LTspice-Library repo
  tests/unit/             engine + topology unit tests (analytic references)
  tests/functional/       API end-to-end tests (FastAPI TestClient)
frontend/           Angular + PrimeNG single-page app (drag & drop UI)
docker-compose.yml  one-command local deployment
.github/workflows/  CI: lint, unit tests, coverage gate (80%), build, docker
```

## Boards

The kit contains ten PCBs in four designs:

| Order code | Board | Rating | Slots |
|---|---|---|---|
| 7449981 | Line Filter | 250 V AC, THT | R, CX1, CMC, CX2, CY1, CY2 |
| 7449982 | Differential Filter (T) | 250 V AC, THT | R, CX, CMC, CY1, CY2, L1, L2 |
| 7449983 | DC 2stepCMC Filter (2 Pi) | 80 V DC, SMT | CX1..CX4, CMC1, CMC2 or L1/L2, CY1, CY2 |
| 7449984 | Multiple Line Filter | 250 V AC, THT | fuse, VDR, CX1, R, CMC, CX2, CY1, CY2 |

Topologies are hardcoded per board in `core/boards.py` and were derived from
the public product pages and schematic figures on we-online.com.

## Component data provenance

Only publicly available data is used:

- kit contents and ratings: [design kit page](https://www.we-online.com/en/components/products/DESIGNKIT_744998)
- choke order codes + ratings: public series catalog pages (WE-CMB, WE-LF,
  WE-CMBNC), matched by rated current / inductance / DCR
- **genuine SPICE models** (full wideband ladder models): the public
  [WurthElektronik/LTspice-Library](https://github.com/WurthElektronik/LTspice-Library),
  shipped under `backend/src/emc_filter/data/spice/` with the WE license terms
- **genuine KiCad footprints**: the public
  [WurthElektronik/KiCad-Library](https://github.com/WurthElektronik/KiCad-Library),
  shipped under `backend/src/emc_filter/data/footprints/` with the WE license terms
- **genuine 3D models**: the same repo's `3dmodels/` STEP files, converted to
  binary STL by `backend/scripts/convert_step_models.py` (gmsh/OpenCASCADE)
  into `frontend/public/assets/models/`
- **real board layouts**: the WE EAGLE .brd/.sch design files, extracted by
  `backend/scripts/extract_eagle_layouts.py` into `data/layouts.json`
  (board outline + true component positions); topologies validated against
  the .sch netlists
- parasitics for the lumped fallback models: parsed from the LTspice library
  by `backend/scripts/extract_we_models.py`

> Known upstream gap: `WE-CMB.lib` and `WE-LF.lib` on the master branch of the
> LTspice-Library reference base subcircuits (`CMB`, `LF`, `LF26`) that are not
> defined in the repo. Affected parts fall back to a lumped L/DCR/Cw model
> (with a warning in exported netlists). WE-CMBNC models and all kit capacitor
> models are complete and used at full fidelity.

## Simulation model

Small-signal AC analysis in the frequency domain (no transient SPICE). Parts
with complete genuine WE models are stamped as their full wideband ladder
network (parsed from the WE .subckt files); the rest use lumped equivalent
circuits (capacitors C+ESR+ESL, chokes as two coupled windings with DCR and
winding capacitance). The populated board is stamped into a nodal admittance
matrix and solved per frequency point.

- **Insertion loss** (CISPR 17 style): `20*log10(|V_load, no filter| / |V_load, with filter|)`
- **DM termination**: Zs across L–N, ZL across Lo–No
- **CM termination**: Zs from each of L/N to PE, ZL from each of Lo/No to PE
- **Input impedance**: voltage across the input port over the current entering it

## Development

Backend (Python 3.11+):

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest                      # unit + functional tests, coverage gate 80%
uvicorn emc_filter.api.app:app --reload
```

Frontend (Node 22):

```bash
cd frontend
npm ci
npm start                   # dev server on :4200, proxies /api to :8000
```

Everything in containers:

```bash
docker compose up --build   # UI on http://localhost:4200
```

## Testing strategy

- **Unit tests** (`backend/tests/unit`): the MNA solver is verified against
  analytic solutions (resistor divider, RC lowpass, series/parallel resonance,
  CM/DM behaviour of coupled windings); board builders against topology
  properties (e.g. empty board ~ 0 dB IL, CMC blocks CM but passes DM).
- **Functional tests** (`backend/tests/functional`): full HTTP round trips for
  every endpoint, including all three SPICE dialects and the KiCad zip.
- **Simulator cross-validation** (`tests/functional/test_ngspice_xcheck.py`):
  exported netlists are executed in real ngspice (when installed) and the
  insertion loss must agree with the engine's own sweep — for both the lumped
  models and the genuine WE ladder models.
- **Coverage gate**: CI fails below 80% line coverage
  (`--cov-fail-under=80` in `backend/pyproject.toml`).
- **Frontend**: Angular unit tests + production build in CI.
- **Data integrity**: `extract_we_models.py` refuses to write values whose
  model inductance is implausible for the datasheet rating; component entries
  without a public source keep `null` fields instead of invented values.

## License

TBD - placeholder until WE open-source guidance is confirmed.
