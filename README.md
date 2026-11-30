# ASTANA 24 — steel pedestrian bridge

A study design of a 24 m single-span steel footbridge over an urban road in Astana: a half-through (pony) Warren truss with verticals and a reinforced concrete deck.

> **Study project for an engineering portfolio. Not approved construction documentation. Do not build from it.**

![Overview render of the bridge](07_VISUALIZATION/A24_render_1_overview.png)

## Structure

| Item | Value |
| --- | --- |
| Span | 24.0 m, 8 panels of 3.0 m |
| Truss | 2.4 m high, 3.40 m between truss centres |
| Walkway | 3.00 m clear, 150 mm non-composite concrete slab |
| Top chord | SHS 180×180×8, held sideways by U-frames only |
| Bottom chord | SHS 150×150×8 |
| Diagonals | SHS 120×120×8 at the ends, SHS 100×100×6 inside |
| Steel | S355 |
| Design basis | Eurocodes as adopted in Kazakhstan; several values still to be confirmed |

## Progress

| Stage | Content | State |
| --- | --- | --- |
| 1 | [Design basis](docs/01_design_basis.md) | Draft complete |
| 2 | [Manual calculations](docs/02_manual_calculations.md) | Draft complete |
| 3 | [Autodesk Robot analysis](docs/03_robot_analysis.md) | Model input and checks prepared; **not yet run in Robot** |
| 4 | Member, slab, connection, bearing and foundation design | Not started |
| 5 | Revit model and AutoCAD drawings | Not started |

## Preliminary results

Factored forces in kN unless noted. The 3D values come from a Python frame solver written for this project, not from commercial software.

| Result | Hand calculation | 3D frame solver |
| --- | --- | --- |
| Top chord compression | 764 | 769 |
| Bottom chord tension | 876 | 754 (884 with sliding stringers) |
| End diagonal compression | 428 | 431 |
| Bearing vertical reaction, max / min | 306 / 22 | 306 / 22 |
| Midspan deflection, permanent / pedestrian, mm | 19.3 / 12.0 | 17.9 / 11.0 |

Open points:

- The top chord utilisation is 0.83, or 0.91 with softer joints. A 10 mm wall is recommended unless second-order analysis shows 8 mm is enough.
- The estimated first vertical frequency is about 4 Hz, so a pedestrian comfort check is required.
- Wind, snow, seismic and several partial and combination factors still need checking against the official texts.
- The 6.0 m soffit clearance is an unconfirmed assumption.

## Views

| Walkway | Steel structure |
| --- | --- |
| ![Walkway view](07_VISUALIZATION/A24_render_2_walkway.png) | ![Steel structure](07_VISUALIZATION/A24_render_3_steel_frame.png) |

The steel in the renders follows the analysis nodes and preliminary section sizes. Abutments, bearings, road, parapets, people and landscape are illustration only. Joints are not modelled.

## Repository layout

| Folder | Content |
| --- | --- |
| `docs/` | Reports for stages 1 to 3 |
| `01_DESIGN_BASIS/` | Input data workbook |
| `02_MANUAL_CALCULATIONS/` | Calculation workbook with live formulas |
| `03_ROBOT_ANALYSIS/` | Robot input tables, result checks and a DXF wireframe |
| `07_VISUALIZATION/` | Renders and force diagrams |
| `calcs/` | Python scripts that generate the files above |

## Running the scripts

Python 3 with the standard library only. From the repository root:

```bash
python calcs/build.py out
python calcs/stage2.py out
python calcs/svg.py out
python calcs/stage3.py out
python calcs/test3.py
```

Generated files go to `out/ASTANA_24_BRIDGE/`. `test3.py` exercises the check formulas in the Stage 3 workbook.

The renders were made with Blender 5.3:

```bash
blender --factory-startup --background --python-exit-code 1 --python calcs/render3d.py -- out/render final
```
