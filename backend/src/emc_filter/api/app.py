"""HTTP API for the EMC filter designer."""

from __future__ import annotations

import io
import zipfile
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse, Response
from pydantic import BaseModel, Field

from emc_filter.core.boards import BOARDS, IncompletePartDataError, get_board
from emc_filter.core.components import ComponentLibrary
from emc_filter.core.schematics import schematic_svg
from emc_filter.core.simulate import SimConditions, simulate
from emc_filter.export.kicad import generate_bundle
from emc_filter.export.pdf import generate_pdf
from emc_filter.export.spice import export_spice
from emc_filter.export.summary import generate_summary

app = FastAPI(title="EMC Filter Designer", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_library = ComponentLibrary.load_default()


class ConditionsModel(BaseModel):
    mode: Literal["dm", "cm"] = "dm"
    z_source_ohm: float = Field(50.0, gt=0)
    z_load_ohm: float = Field(50.0, gt=0)
    f_start_hz: float = Field(10e3, gt=0)
    f_stop: float = Field(100e6, gt=0)
    points: int = Field(201, ge=2, le=2001)


class DesignRequest(BaseModel):
    board: str
    assignment: dict[str, str | None] = Field(default_factory=dict)
    conditions: ConditionsModel = Field(default_factory=ConditionsModel)


def _resolve(req: DesignRequest):
    try:
        board = get_board(req.board)
    except KeyError as e:
        raise HTTPException(404, str(e)) from None
    assignment = {}
    for slot in board.slots:
        part_id = req.assignment.get(slot.slot_id) or slot.fixed_part
        if part_id is None:
            assignment[slot.slot_id] = None
            continue
        try:
            assignment[slot.slot_id] = _library.get(part_id)
        except KeyError as e:
            raise HTTPException(422, str(e)) from None
    conditions = SimConditions(**req.conditions.model_dump())
    return board, assignment, conditions


@app.get("/api/boards")
def list_boards():
    return [
        {
            "order_code": b.order_code,
            "name": b.name,
            "description": b.description,
            "voltage_rating": b.voltage_rating,
            "mounting": b.mounting,
            "size_mm": list(b.size_mm),
            "outline": b.outline,
            "layout": [{"slot": s, "x": x, "y": y, "rot": b.layout_rot.get(s, "R0")} for s, x, y in b.layout],
            "model_transforms": b.model_transforms,
            "silkscreen": b.silkscreen,
            "solder_mask": b.solder_mask,
            "holes": [{"x": x, "y": y, "drill": d} for x, y, d in b.holes],
            "traces": b.traces,
            "pads": b.pads,
            "slots": [vars(s) for s in b.slots],
        }
        for b in BOARDS
        if b.order_code != "7449981"
    ]


@app.get("/api/components")
def list_components(kind: str | None = None):
    entries = _library.for_slot(kind) if kind else _library.all()
    return [
        {"part_id": e.part_id, "kind": e.kind, **vars(e.part)} for e in entries
    ]


@app.post("/api/simulate")
def run_simulation(req: DesignRequest):
    """Always compute both noise modes: the UI shows DM and CM together."""
    board, assignment, conditions = _resolve(req)
    out = {}
    for mode in ("dm", "cm"):
        try:
            sweep = simulate(board, assignment, SimConditions(**{**vars(conditions), "mode": mode}))
        except IncompletePartDataError as e:
            raise HTTPException(422, str(e)) from None
        out[mode] = {"mode": mode, "points": [vars(p) for p in sweep]}
    return out


@app.get("/api/boards/{order_code}/schematic.svg")
def board_schematic(order_code: str):
    try:
        get_board(order_code)
    except KeyError as e:
        raise HTTPException(404, str(e)) from None
    return Response(schematic_svg(order_code), media_type="image/svg+xml")


@app.post("/api/export/spice/{simulator}", response_class=PlainTextResponse)
def export_spice_file(simulator: Literal["ltspice", "qspice", "ngspice"], req: DesignRequest):
    board, assignment, conditions = _resolve(req)
    try:
        text = export_spice(board, assignment, conditions, simulator)
    except IncompletePartDataError as e:
        raise HTTPException(422, str(e)) from None
    ext = {"ltspice": "cir", "qspice": "qsch.net", "ngspice": "cir"}[simulator]
    return PlainTextResponse(
        text,
        headers={"Content-Disposition": f'attachment; filename="{board.order_code}.{ext}"'},
    )


@app.post("/api/export/kicad")
def export_kicad(req: DesignRequest):
    board, assignment, _ = _resolve(req)
    bundle = generate_bundle(board, assignment)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for path, content in bundle.items():
            zf.writestr(path, content)
    return Response(
        buf.getvalue(),
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{board.order_code}_kicad.zip"'},
    )


@app.post("/api/export/summary")
def export_summary(req: DesignRequest):
    """PDF design summary: schematic, charts, board render, BOM."""
    board, assignment, conditions = _resolve(req)
    sweeps = {}
    for mode in ("dm", "cm"):
        try:
            sweeps[mode] = simulate(
                board, assignment, SimConditions(**{**vars(conditions), "mode": mode})
            )
        except IncompletePartDataError:
            sweeps[mode] = []
    pdf = generate_pdf(board, assignment, conditions, sweeps)
    return Response(
        pdf,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{board.order_code}_summary.pdf"'
        },
    )


@app.post("/api/export/summary.md", response_class=PlainTextResponse)
def export_summary_markdown(req: DesignRequest):
    board, assignment, conditions = _resolve(req)
    try:
        sweep = simulate(board, assignment, conditions)
    except IncompletePartDataError:
        sweep = []
    return PlainTextResponse(
        generate_summary(board, assignment, conditions, sweep),
        headers={
            "Content-Disposition": f'attachment; filename="{board.order_code}_summary.md"'
        },
    )
