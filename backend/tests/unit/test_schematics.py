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
    assert capacitor.find(f"{SVG}text[@class='slot-label']").attrib["x"] == "200"
    series = capacitor.find(f"{SVG}text[@data-slot-series='CX']")
    assert series is not None
    assert series.attrib["x"] == "262"
    assert series.attrib["text-anchor"] == "start"


def test_pdf_schematic_contains_series_and_order_code():
    drawing = schematic_drawing("7449983", {"CX1": ("WCAP-CSGP", "885012210001")})
    text = [shape.text for shape in drawing.contents if isinstance(shape, String)]
    assert "WCAP-CSGP" in text
    assert "885012210001" in text
