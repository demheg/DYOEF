# Design Your EMC Filter — Agent Guidance

## Corporate design constraints

Use Würth Elektronik's approved palette before introducing any other color.
Other colors are permitted only when absolutely necessary; document the reason
and keep them out of primary branding and functional component coding.

| Name | RGB | Hex |
|---|---|---|
| Red | 227, 0, 11 | `#e3000b` |
| Black | 29, 37, 45 | `#1d252d` |
| Grey | 51, 63, 72 | `#333f48` |
| Middle grey | 124, 135, 142 | `#7c878e` |
| Light grey | 193, 198, 200 | `#c1c6c8` |
| Light green | 187, 179, 35 | `#bbb323` |
| Dark green | 40, 97, 64 | `#286140` |
| Light yellow | 240, 179, 35 | `#f0b323` |
| Dark yellow | 219, 138, 6 | `#db8a06` |
| Light blue | 72, 169, 197 | `#48a9c5` |
| Dark blue | 0, 86, 112 | `#005670` |

### Usage

- Red is the primary WE brand and action color.
- Use black for primary text, grey for structural elements, middle grey for
  secondary text, and light grey for surfaces and backgrounds.
- Functional component colors should use the approved palette consistently in
  the schematic, component details, and 3D view. A selected component and its
  schematic symbol must share the same highlight color.
- Keep full-filter curves visible: differential red and common mode black. A
  selected component adds an overlay with a lighter differential tone and a
  darker common-mode tone from that component's approved functional color.
- Functional assignments: all capacitors dark green, CMCs dark blue,
  differential chokes/diodes and protection components light yellow, and
  resistors/fuse components dark green. Do not use gray for functional component highlighting;
  it does not provide enough selection contrast.
- Prefer restrained colors and good contrast; do not introduce arbitrary green,
  blue, or other off-palette colors for visual effects.

## Typography

Titillium is mandatory for application text. Use the Titillium Web/Titillium
family throughout the UI, including labels, menus, inputs, and chart text.
Provide an explicit local or publicly accessible font asset; do not rely on a
browser's default sans-serif font as the intended design.

## Public-source constraint

Use only information and assets publicly available from Würth Elektronik's
website or official WE GitHub repositories. Do not infer component dimensions,
ratings, footprints, or model geometry from unofficial sources.
