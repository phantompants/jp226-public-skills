# Validation and release

## Checklist

Record each as Pass, Fail, N/A or Not checked, with evidence. "Looks right" is not evidence.

| No. | Check | How |
|---|---|---|
| 1 | Views agree | Same feature has the same size and position in every view and section; projection method matches the symbol |
| 2 | Dimensions close | Add chains against overall sizes; no missing or duplicate dimension |
| 3 | Interfaces compatible | Compare with mating part data |
| 4 | Assembly clearances | Stack-up, worst case; no interference unless intended |
| 5 | Material and process feasible | Material suits the process, loads and environment |
| 6 | Walls and geometry feasible | Minimum wall, radius, draft, tool access, build limits |
| 7 | GD&T valid | Each control has a feature, a reason and a legal datum reference; form controls carry no datum |
| 8 | Datums consistent | Same A, B, C everywhere; stable, accessible, repeatable |
| 9 | BOM complete | Every part ballooned once; quantities match |
| 10 | Inspectable | Every toleranced characteristic has a method able to measure it |
| 11 | Tolerances achievable | Against supplier capability, or marked unconfirmed |
| 12 | Standards | Cited standards current and applied consistently |
| 13 | Traceability | Every value tagged `C`, `D`, `P`, `A` or `TBD` |
| 14 | Legibility | Render each sheet and look at it: no overlaps, readable at sheet size |

## Report layout

1. Drawing, revision, release status and date.
2. Source data used.
3. Checklist results.
4. Contradictions found (both values and where each came from).
5. Unresolved items: `TBD`, `P`, `A`, with who needs to decide.
6. Corrections made and why.
7. What was not checked.

## Release status

| Status | Minimum condition |
|---|---|
| CONCEPT | Intent shown; major data missing |
| PRELIMINARY DESIGN | Geometry largely defined; `P`, `A` or `TBD` items remain |
| DESIGN REVIEW | No unresolved item blocks review; checklist run; open items listed |
| APPROVED FOR PROTOTYPE | Named person approved, with date; remaining risks accepted in writing |
| APPROVED FOR MANUFACTURING | Named person approved, with date; no `TBD`, `A` or unapproved `P`; no failed or unchecked item |

Print the status on every sheet. Any change after approval raises the revision and returns the status to what the new content supports.
