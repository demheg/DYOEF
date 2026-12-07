"""Layout and annotation tests for the interactive and PDF schematics."""

import xml.etree.ElementTree as ET

from reportlab.graphics.shapes import String

from emc_filter.core.schematics import schematic_drawing, schematic_svg

SVG = "{http://www.w3.org/2000/svg}"


def test_component_labels_are_close_and_have_series_and_order_code_nodes():
    root = ET.fromstring(schematic_svg("7449982"))
    cmc = root.find(f"{SVG}g[@data-slot='CMC']")
    assert cmc is not None
    assert cmc.find(f"{SVG}text[@class='slot-label']").attrib["y"] == "310"
    assert cmc.find(f"{SVG}text[@data-slot-series='CMC']").attrib["y"] == "326"
    assert cmc.find(f"{SVG}text[@data-slot-value='CMC']").attrib["y"] == "340"

    capacitor = root.find(f"{SVG}g[@data-slot='CX']")
    assert capacitor is not None
    label = capacitor.find(f"{SVG}text[@class='slot-label']")
    series = capacitor.find(f"{SVG}text[@data-slot-series='CX']")
    order_code = capacitor.find(f"{SVG}text[@data-slot-value='CX']")
    assert label is not None and series is not None and order_code is not None
    assert label.attrib["x"] == "210"
    assert series.attrib["x"] == label.attrib["x"]
    assert order_code.attrib["x"] == label.attrib["x"]
    assert float(series.attrib["y"]) > float(label.attrib["y"])
    assert float(order_code.attrib["y"]) > float(series.attrib["y"])
    assert series.attrib["text-anchor"] == order_code.attrib["text-anchor"] == "middle"


def test_terminal_labels_sit_left_of_circles_and_rails_start_at_circle_edges():
    root = ET.fromstring(schematic_svg("7449982"))
    label = root.find(f"{SVG}text[@class='terminal-label']")
    assert label is not None
    assert label.text == "L"
    assert label.attrib["x"] == "24"
    assert label.attrib["y"] == "106"
    first_rail = root.find(f"{SVG}line[@x1='47']")
    assert first_rail is not None
    assert first_rail.attrib["y1"] == "100"
    rails = [line for line in root.findall(f"{SVG}line") if line.attrib["x2"] == "853"]
    assert rails


def test_component_label_positions_match_reference_layout():
    root = ET.fromstring(schematic_svg("7449982"))
    resistor = root.find(f"{SVG}g[@data-slot='R']")
    capacitor = root.find(f"{SVG}g[@data-slot='CX']")
    assert resistor is not None and capacitor is not None
    assert resistor.find(f"{SVG}text[@class='slot-label']").attrib == {
        "x": "104", "y": "246", "class": "slot-label", "text-anchor": "middle"
    }
    assert capacitor.find(f"{SVG}text[@class='slot-label']").attrib["x"] == "210"
    assert capacitor.find(f"{SVG}text[@class='slot-label']").attrib["y"] == "246"


def test_pdf_schematic_contains_series_and_order_code():
    drawing = schematic_drawing("7449983", {"CX1": ("WCAP-CSGP", "885012210001")})
    text = [shape.text for shape in drawing.contents if isinstance(shape, String)]
    assert "WCAP-CSGP" in text
    assert "885012210001" in text
