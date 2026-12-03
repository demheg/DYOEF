"""Regression tests for the public EAGLE board geometry extraction."""

import json
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import pytest

from emc_filter.core.eagle import extract_board_graphics, parse_brd

BOARDS = Path(__file__).resolve().parents[3] / "frontend/public/assets/boards"


def source_copper_primitives(root: ET.Element) -> Counter:
    board = root.find("./drawing/board")
    assert board is not None
    counts = Counter()
    containers = [board.find("plain"), *board.findall("./signals/signal")]
    packages = {package.get("name"): package for package in board.findall("./libraries/library/packages/package")}
    containers.extend(
        packages[element.get("package")]
        for element in board.findall("./elements/element")
        if element.get("package") in packages
    )
    for container in containers:
        if container is None:
            continue
        for item in container:
            layer = item.get("layer")
            if layer not in {"1", "16"}:
                continue
            if item.tag == "text" and not (item.text or "").strip():
                continue
            if item.tag in {"wire", "polygon", "rectangle", "circle", "text"}:
                kind = "rect" if item.tag == "rectangle" else item.tag
                counts[(kind, layer)] += 1
    return counts


def extracted_copper_primitives(graphics: dict) -> Counter:
    return Counter(
        (item["kind"].removesuffix("_bottom"), item["layer"]) for item in graphics["traces"] if item["kind"] != "via"
    )


def test_every_copper_primitive_is_preserved_exactly_once():
    for path in BOARDS.glob("*.brd"):
        root = ET.parse(path).getroot()
        board = parse_brd(path)
        graphics = extract_board_graphics(path, board.origin_mm)
        assert extracted_copper_primitives(graphics) == source_copper_primitives(root), path.name
        expected_vias = len(root.findall("./drawing/board/signals/signal/via"))
        assert sum(item["kind"] == "via" for item in graphics["traces"]) == expected_vias


def test_custom_layer_names_control_print_and_side():
    multiple = extract_board_graphics(BOARDS / "DesignYourEMCFilter_Multiple-Line-Filter_Rev_17b.brd", (0, 0))
    text = "\n".join(item["text"] for item in multiple["silkscreen"] if item["kind"] == "text")
    assert "Design Your EMC-Filter" in text
    assert "5mm clearance" not in text
    assert {item["layer"] for item in multiple["silkscreen"]} == {"21", "101"}

    dc = extract_board_graphics(BOARDS / "DC_2stepCMC_Filter_Rev16c.brd", (0, 0))
    logo_rects = [item for item in dc["silkscreen"] if item["source"] == "LOGO_WE_20MM_TPRINT"]
    assert len(logo_rects) == 1328
    assert {item["layer"] for item in logo_rects} == {"100"}
    assert {item["side"] for item in logo_rects} == {"bottom"}


def test_keepout_and_restrict_layers_are_never_extracted_for_rendering():
    print_names = {"tplace", "bplace", "tprint", "bprint", "customsilk"}
    for path in BOARDS.glob("*.brd"):
        root = ET.parse(path).getroot()
        layers = {
            layer.get("number"): layer.get("name", "").lower() for layer in root.findall("./drawing/layers/layer")
        }
        board = parse_brd(path)
        graphics = extract_board_graphics(path, board.origin_mm)
        assert all(layers[item["layer"]] in print_names for item in graphics["silkscreen"])
        assert all(
            "keepout" not in layers[item["layer"]] and "restrict" not in layers[item["layer"]]
            for section in graphics.values()
            for item in section
            if item["layer"] in layers
        )


def test_via_restring_uses_the_board_design_rules():
    dc = extract_board_graphics(BOARDS / "DC_2stepCMC_Filter_Rev16c.brd", (0, 0))
    via = next(item for item in dc["traces"] if item["kind"] == "via")
    assert via["diameter"] == pytest.approx(0.6 + 2 * 0.2286)


def test_package_pad_rotation_and_origin_are_applied():
    board = parse_brd(BOARDS / "Design your EMC-Filter_Linefilter_Rev16d.brd")
    graphics = extract_board_graphics(BOARDS / "Design your EMC-Filter_Linefilter_Rev16d.brd", board.origin_mm)
    pad = next(
        item
        for item in graphics["pads"]
        if item["kind"] == "smd"
        and item["source"] == "C2220K"
        and item["x"] == pytest.approx(77.47)
        and item["y"] == pytest.approx(26.68)
    )
    assert pad["rot"] == 270


def test_we_fi_models_use_their_own_eagle_pad_registrations():
    path = Path(__file__).resolve().parents[3] / "backend/src/emc_filter/data/layouts.json"
    layouts = json.loads(path.read_text())["7449982"]
    expected_x = {
        "we-fi-7447053": 83.725,
        "we-fi-7447021": 82.225,
        "we-fi-7447071": 80.225,
    }
    for slot, expected_y in (("L1", 13.208), ("L2", 49.911)):
        transforms = layouts["slots"][slot]["transforms"]
        assert set(transforms) == set(expected_x)
        for part, expected in expected_x.items():
            assert transforms[part]["tx"] == pytest.approx(expected, abs=0.001)
            assert transforms[part]["ty"] == pytest.approx(expected_y, abs=0.001)
