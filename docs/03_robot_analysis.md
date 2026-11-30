# Stage 3 — Robot analysis

You build and run the model in Autodesk Robot; this report gives the steps and the values to compare against. **Nothing here has been run in Robot.** Expected values come from a separate 3D frame solver written for this project. It reproduces the Stage 2 plane-truss forces and balances every load case against its reactions.

## 1. What to expect

The 3D model (M2) agrees closely with the hand work for most results. Factored forces in kN unless noted.

| Result | Stage 2 hand | M2 expected |
| --- | --- | --- |
| Top chord compression | 764 | 769 |
| Bottom chord tension | 876 | 754 (884 with sliding stringers) |
| End diagonal compression | 428 | 431 |
| First inner diagonal tension | 306 | 308 |
| Post tension | 76 | 75 |
| Plan bracing force | 106 | 116 |
| Bearing vertical, max / min | 306 / 22 | 306 / 22 |
| Bearing A, along / across | 106 / 91 | 106 / 91 |
| Midspan deflection, permanent / pedestrian, mm | 19.3 / 12.0 | 17.9 / 11.0 |

Bracing at 113 kN compression is 0.71 of its resistance (0.67 in Stage 2).

Three results change what Stage 4 must do.

**Top chord has less margin.** A separate buckling model of the chord on its 7 U-frames, with the real segment forces and free chord ends, gives a critical force of 1329 kN against 1395 kN from the formula. The ratio becomes **0.83** (0.91 with joints 30 % softer), replacing 0.80 in Stage 2. Adding the M2 secondary moments as a simple linear sum gives 0.90, or 0.98 with soft joints.

| Top chord option | Chord ratio, normal / soft joints | Chord with moments added | Post ratio, normal / soft joints | Extra steel |
| --- | --- | --- | --- | --- |
| SHS 180×180×8 (current) | 0.83 / 0.91 | 0.90 / 0.98 | 0.85 / 0.95 | – |
| SHS 180×180×10 | 0.73 / 0.85 | 0.80 / 0.91 | 0.80 / 0.91 | 0.36 t |

I recommend planning for the 10 mm wall unless the Stage 4 second-order analysis with imperfections shows that 8 mm is enough. The Design Basis still lists 8 mm.

**Stringers act as extra ties.** If each stringer is fixed along its axis at both ends, M2 puts up to 168 kN of tension into it and bends the cross girders sideways (up to about 20 kNm). If one end can slide (variant M2b), that force disappears and the bottom chord rises to 884 kN. Design each member for the larger case until the connection is chosen.

| Screening ratio, N/N\_pl + M/M\_pl | Stringers fixed (M2) | One end sliding (M2b) |
| --- | --- | --- |
| Stringer | 0.64 | 0.40 |
| Cross girder | 0.59 | 0.39 |
| Bottom chord | 0.58 | 0.64 |

These ratios only rank the cases. They are not code checks. Under combinations with vertical wind, M2 puts the off-centre part on one outer stringer. This suits truss and bearing forces but overstates local bending in that stringer and the cross girders.

**The post moment rises too.** The lower critical force increases the amplified wind force at the top of each post. With the Stage 2 formula, the design moment becomes **41.2 kNm** (ratio 0.85) in place of 39.9 kNm (0.83), or 46.0 kNm (0.95) with soft joints, above the 0.90 design target. A 10 mm top chord gives 38.4 kNm (0.80), or 44.1 kNm (0.91). Linear M2 shows only about 10 kNm because it has no imperfection force or second-order amplification, so do not design the post from the Robot value.

## 2. Files and setup

| File | Use |
| --- | --- |
| 03\_ROBOT\_ANALYSIS / A24\_wireframe\_revA.dxf | Visual cross-check of geometry, mm |
| 03\_ROBOT\_ANALYSIS / A24\_stage3\_robot\_revA.xlsx | Nodes, bars, releases, loads, combinations, result checks |

Start a 3D frame project in kN and m. Set the European section catalogue and steel S355 (E = 210 000 MPa). Menu names differ slightly between Robot versions.

## 3. Model M1: plane truss first

1. In a separate plane truss project (XZ plane), model the left truss only: nodes 101–109 and 121–127, all joints pinned.
2. Supports: node 101 holds UX and UZ; node 109 holds UZ.
3. Switch self-weight off. Apply downward loads at nodes 101–109, with half values at 101 and 109.

| Case | Load per inner node, kN |
| --- | --- |
| G, permanent | 30.51 |
| Q, pedestrian | 19.00 |
| ULS-02 | 76.44 |

4. Enter results in sheet CheckM1. All rows should be within 5 %. Do not start M2 until they are.

## 4. Model M2: 3D frame

1. Type or paste sheets Nodes and Bars, keeping their numbers; match the column order to the headers your Robot version shows. Use the DXF only to compare shapes: importing it gives different node and bar numbers, so supports, bar lists and check rows would not match.
2. **Stop and count: 59 nodes and 126 bars.** Do not intersect bars. The plan bracing crosses the three stringer lines in the drawing but is not connected to them.
3. Assign sections.

| Members | Section |
| --- | --- |
| Top chords | SHS 180×180×8 |
| Bottom chords | SHS 150×150×8 |
| End diagonals and posts | SHS 120×120×8 |
| Inner diagonals | SHS 100×100×6 |
| Plan bracing | SHS 90×90×5 |
| Cross girders | IPE 270, web vertical |
| Stringers | IPE 160, web vertical |

4. Set releases in bar local axes. Keep torsion fixed everywhere.

| Members | Bottom or start end | Top or far end |
| --- | --- | --- |
| Diagonals, stringers, plan bracing | Free Ry and Rz | Free Ry and Rz |
| Posts | Free only the rotation about the local axis parallel to global Y | Free both bending rotations |
| Chords, cross girders | None | None |

Display the local axes before releasing the posts. The bottom of each post must stay rigid about global X, because this is what holds the top chord.

5. Add supports in global axes. All rotations stay free.

| Node | Bearing | Held |
| --- | --- | --- |
| 101 | A | UX, UY, UZ |
| 201 | B | UZ |
| 109 | C | UY, UZ |
| 209 | D | UZ |

6. Run Robot's structure verification and tick off sheet ModelCheck.

## 5. Loads and combinations

Bar lists and exact values are in sheet Loads. All line loads act in global axes.

| Case | Content | Total, kN |
| --- | --- | --- |
| LC01 | Self-weight, factor 1.10 | 87 down |
| LC02 | Superimposed dead: outer stringers 5.45, middle 5.80 kN/m | 401 down |
| LC03 | Pedestrian: outer 3.80, middle 5.07 kN/m | 304 down |
| LC05 | Pedestrian longitudinal, 0.422 kN/m per stringer | 30 along X |
| LC6AP, LC6AM | Wind across, toward +Y or −Y, on the chords, with a vertical couple | 120 across |
| LC6B | Wind along, on the bottom chords | 60 along X |
| LC6DP, LC6DM, LC6UP | Vertical wind, off-centre on the stringers | 131 down or up |
| LC07 | Snow | 92 down |
| LC8P, LC8M | Uniform temperature +44.6 K, −54.0 K | 0 |
| T1 | Test: 1 kN outward at nodes 124 and 224 | 0 |

Robot names these cases by number. Put the name above in each case label so the combinations match.

| Combination | Factors |
| --- | --- |
| ULS-01 | 1.35 (LC01 + LC02 + LC03 + LC05) |
| ULS-01W | ULS-01 + 0.45 (LC6AP + LC6DP) |
| ULS-02P | 1.35 G + 0.54 (LC03 + LC05) + 1.5 (LC6AP + LC6DP) |
| ULS-02M | 1.35 G + 0.54 (LC03 + LC05) + 1.5 (LC6AM + LC6DM) |
| ULS-02X | 1.35 G + 0.54 (LC03 + LC05) + 1.5 LC6B |
| ULS-04 | 1.35 G + 1.5 LC07 + 0.45 (LC6AP + LC6DP) |
| ULS-06 | 1.00 G + 1.5 (LC6AP + LC6UP) |
| PERM | 1.00 G |

G means LC01 + LC02. Enter them as linear manual combinations. Not included yet: partial-length pedestrian load (needed for the stress reversal in the middle diagonals), the 10 kN concentrated load, construction stages and SLS temperature combinations.

## 6. Run order

1. **Linear static.** Fill sheet CheckLoads first. Reaction totals must match before any other result counts.
2. **Test cases.** T1 moves node 124 by about 1.39 mm. Temperature cases give no bar force; node 109 moves about 12.8 mm in LC8P and 15.6 mm in LC8M.
3. **Combinations.** Fill sheet CheckM2.
4. **Linear buckling on ULS-02P**, at least 5 modes. Expect a top chord sideways mode at a load factor near 1.7 (accept 1.38–2.07). Member buckling of single diagonals is not captured well with one bar per member.
5. **Modal analysis**, 10 modes, mass in X, Y and Z. Robot normally counts bar mass itself, so convert only LC02 to mass. Total mass should be 49.0–49.8 t; a value near 58 t means steel was counted twice.
6. **Second modal run** with 50.4 kN of pedestrian mass (0.7 kN/m²) added.
7. **M2b.** Also free local UX at the far end of every stringer segment, rerun, and fill sheet CheckM2b.
8. The deck shell model (M3) comes after M2 agrees.

| Frequency estimate, Hz | Empty | With pedestrians |
| --- | --- | --- |
| Mainly vertical | 4.0 | 3.8 |
| Mainly sideways or twisting | 3.2 | 3.1 |

These come from static deflected shapes, not a modal analysis, and are likely on the high side: Robot may give equal or lower values. The Design Basis requires a comfort check below 5 Hz vertical and below 2.5 Hz sideways or twisting, so the vertical check is already needed. Report any sideways mode under 2.5 Hz.

## 7. When a row says CHECK

| Symptom | Look at first |
| --- | --- |
| Instability or mechanism warning | Torsion released; post bottom free about global X (wrong local axis); missing support |
| Reaction totals differ | Load value, missed bars, self-weight entered twice |
| Forces in temperature cases | An extra restraint at B, C or D |
| T1 movement not about 1.39 mm | Post or cross girder section; top chord not continuous |
| Cross girder deflection or moment wrong | IPE section rotated |
| Buckling factor outside 1.38–2.07 | Top chord or post releases, post section, extra restraints; check that the mode shown is the top chord one |
| Node or bar count above 59 / 126 | Bars were intersected or duplicated |

Differences of 1–3 % are normal, for example from catalogue section properties or shear deformation. Do not edit a load only to make a result match.

## 8. Send back

- The filled workbook.
- Screenshots: 3D model with sections, releases, ULS-02P deflected shape and axial forces, first buckling mode, first vertical and sideways vibration modes.

## 9. Limits

Both the expected values and the planned Robot runs are linear. They omit imperfections, joint eccentricity and flexibility, slab stiffness and connection checks. Wind, snow and several factors still need checking against the official Kazakhstan texts, as listed in the Design Basis. The 6.0 m soffit clearance is still unconfirmed.
