# Producing files

Check what is available before promising a format.

| Format | Route | If unavailable |
|---|---|---|
| Native CAD | Only through a connected CAD tool | Say not produced |
| STEP | CAD kernel, for example CadQuery or build123d in Python, or a connected 3D tool | Give the parameter table and say no STEP |
| DXF | `scripts/project_views.py`, then `ezdxf` for dimensions, notes and tables | Give SVG or PDF and say it is not CAD-editable |
| DWG | Needs a converter or CAD program | Give DXF and say so |
| PDF | Plot from the DXF (`ezdxf` drawing add-on with `matplotlib`), or HTML/SVG to PDF | Give the source file |

## Projected views

```bash
pip install cadquery ezdxf
python scripts/project_views.py model.step views.dxf --angle third
```

The script writes front, rear, left, right, top, bottom and isometric views at 1:1 from one STEP file, with `VISIBLE` and `HIDDEN` layers, arranged for first or third angle. It assumes the model has Z up and its front face towards -Y; rotate the model if not.

It does **not** make sections, details, exploded views, centre lines, dimensions, GD&T, a border or a title block. Add those from the master geometry, and place views on the sheet at a standard scale. Hidden lines are often turned off on isometric and section views. Tangent edges of fillets are drawn as full lines; thin or remove them if your drawing practice requires it.

## Good practice

- Model first, then project. Do not hand-draw views one by one when a model can be built.
- Take dimension values from the model or parameter table by code; do not retype them.
- Render every sheet to an image and look at it before delivery.
- If no code can run, give the drawing specification (sheet plan, view list, dimension and GD&T tables, notes, BOM) and state that no drawing file was made.

## Faults to check for

Found when testing the skill on a sample assembly:

- **Typed values go wrong.** A note with a hand-typed screw projection disagreed with the model. Build notes and reference values from the model by code too.
- **`ezdxf` dimensions use tick marks by default.** For arrowheads, override `dimtsz` to 0 and `dimblk`, `dimblk1` and `dimblk2` to `""`.
- **Overlaps are only visible in a render.** Check the revision table against the title block, isometric views against notes, view labels against callouts, and table text against cell widths. Render again after each fix.
- **Exploded views hide parts easily.** Offset each part until it and its balloon are clear.
