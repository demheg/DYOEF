"""Design summary export: a markdown report to hand to a WE sales contact."""

from __future__ import annotations

from datetime import date

from emc_filter.core.boards import Board
from emc_filter.core.components import LibraryEntry
from emc_filter.core.simulate import SimConditions, SweepPoint


def _fmt_eng(value: float, unit: str) -> str:
    for prefix, scale in (("G", 1e9), ("M", 1e6), ("k", 1e3), ("", 1.0), ("m", 1e-3), ("u", 1e-6), ("n", 1e-9), ("p", 1e-12)):
        if abs(value) >= scale:
            return f"{value / scale:.3g} {prefix}{unit}"
    return f"{value:.3g} {unit}"


def generate_summary(
    board: Board,
    assignment: dict[str, LibraryEntry | None],
    conditions: SimConditions,
    sweep: list[SweepPoint],
) -> str:
    lines = [
        f"# EMC Filter Design Summary - {board.order_code}",
        "",
        f"Date: {date.today().isoformat()}",
        f"Board: {board.name} (order code {board.order_code})",
        f"Rating: {board.voltage_rating}, {board.mounting} mounting",
        "",
        "## Operating conditions",
        "",
        f"- Noise mode: {conditions.mode.upper()}",
        f"- Source impedance: {conditions.z_source_ohm:g} ohm",
        f"- Load impedance: {conditions.z_load_ohm:g} ohm",
        f"- Frequency range: {_fmt_eng(conditions.f_start_hz, 'Hz')} - "
        f"{_fmt_eng(conditions.f_stop, 'Hz')}",
        "",
        "## Bill of materials",
        "",
        "| Slot | Part | Order code | Key rating |",
        "|---|---|---|---|",
    ]
    for slot in board.slots:
        entry = assignment.get(slot.slot_id)
        if entry is None:
            lines.append(f"| {slot.slot_id} | (not populated) | - | - |")
            continue
        part = entry.part
        rating = getattr(part, "rated_current_a", None) or getattr(part, "rated_voltage_v", None) \
            or getattr(part, "resistance_ohm", None) or "-"
        if isinstance(rating, float):
            rating = _fmt_eng(rating, "A")
        lines.append(
            f"| {slot.slot_id} | {part.series} | {part.order_code or 'TBD'} | {rating} |"
        )

    if sweep:
        best = max(sweep, key=lambda p: p.insertion_loss_db)
        lines += [
            "",
            "## Simulated performance",
            "",
            f"- Max insertion loss ({conditions.mode.upper()}): {best.insertion_loss_db:.1f} dB "
            f"at {_fmt_eng(best.frequency_hz, 'Hz')}",
            "",
            "| Frequency | Insertion loss | |Zin| |",
            "|---|---|---|",
        ]
        step = max(1, len(sweep) // 8)
        for p in sweep[::step]:
            lines.append(
                f"| {_fmt_eng(p.frequency_hz, 'Hz')} | {p.insertion_loss_db:.1f} dB | "
                f"{_fmt_eng(p.zin_mag_ohm, 'ohm')} |"
            )

    lines += [
        "",
        "## Notes for Würth Elektronik",
        "",
        "- Generated with the emc-filter-designer tool for design kit 744998.",
        "- Evaluation boards are for test and evaluation only; they must not be "
        "installed in the final application.",
        "- Please quote the order codes listed above.",
        "",
    ]
    return "\n".join(lines)
