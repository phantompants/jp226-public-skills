#!/usr/bin/env python3
"""Project a STEP model into six orthographic views and an isometric view (DXF, 1:1, mm).

Model convention: Z up, front face towards -Y.
"""
import argparse
import math

import cadquery as cq
import ezdxf
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.BRepLib import BRepLib
from OCP.GeomAbs import GeomAbs_Circle, GeomAbs_Line
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape

# name: (direction from model to viewer, direction that points right on the sheet)
VIEWS = {
    "FRONT": ((0, -1, 0), (1, 0, 0)),
    "REAR": ((0, 1, 0), (-1, 0, 0)),
    "LEFT": ((-1, 0, 0), (0, -1, 0)),
    "RIGHT": ((1, 0, 0), (0, 1, 0)),
    "TOP": ((0, 0, 1), (1, 0, 0)),
    "BOTTOM": ((0, 0, -1), (1, 0, 0)),
    "ISOMETRIC": ((1, -1, 1), (1, 1, 0)),
}


def project(shape, towards_viewer, right):
    """Return (visible edges, hidden edges) in the view's own 2D coordinates."""
    algo = HLRBRep_Algo()
    algo.Add(shape)
    frame = gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*towards_viewer), gp_Dir(*right))
    algo.Projector(HLRAlgo_Projector(frame))
    algo.Update()
    algo.Hide()
    result = HLRBRep_HLRToShape(algo)
    groups = (
        (result.VCompound(), result.Rg1LineVCompound(), result.OutLineVCompound()),
        (result.HCompound(), result.Rg1LineHCompound(), result.OutLineHCompound()),
    )
    output = []
    for compounds in groups:
        edges = []
        for compound in compounds:
            if not compound.IsNull():
                BRepLib.BuildCurves3d_s(compound, 1e-6)
                edges.extend(cq.Shape.cast(compound).Edges())
        output.append(edges)
    return output


def add_edge(space, edge, dx, dy, layer):
    """Add one projected edge. Lines, circles and arcs stay as true DXF entities."""
    curve = BRepAdaptor_Curve(edge.wrapped)
    first, last = curve.FirstParameter(), curve.LastParameter()

    def at(parameter):
        point = curve.Value(parameter)
        return (point.X() + dx, point.Y() + dy)

    attributes = {"layer": layer}
    if curve.GetType() == GeomAbs_Line:
        space.add_line(at(first), at(last), dxfattribs=attributes)
    elif curve.GetType() == GeomAbs_Circle:
        circle = curve.Circle()
        centre = (circle.Location().X() + dx, circle.Location().Y() + dy)
        if abs(last - first) >= 6.283185:
            space.add_circle(centre, circle.Radius(), dxfattribs=attributes)
        else:
            start, middle, end = (
                math.degrees(math.atan2(y - centre[1], x - centre[0]))
                for x, y in map(at, (first, (first + last) / 2, last))
            )
            # DXF arcs run anticlockwise; swap the ends if this edge runs clockwise
            if (middle - start) % 360 > (end - start) % 360:
                start, end = end, start
            space.add_arc(centre, circle.Radius(), start, end, dxfattribs=attributes)
    else:
        points = [at(first + (last - first) * i / 64) for i in range(65)]
        polyline = space.add_lwpolyline(points, dxfattribs=attributes)
        polyline.dxf.flags |= 128  # run the dash pattern along the whole curve


def bounds(edges):
    boxes = [edge.BoundingBox() for edge in edges]
    return (min(b.xmin for b in boxes), max(b.xmax for b in boxes),
            min(b.ymin for b in boxes), max(b.ymax for b in boxes))


def layout(boxes, angle, gap):
    """Offsets that keep views in line with the front view."""
    front = boxes["FRONT"]
    offsets = {"FRONT": (0.0, 0.0)}

    def beside(name, neighbour, sign):
        box, other = boxes[name], boxes[neighbour]
        ox = offsets[neighbour][0]
        dx = ox + (other[1] + gap - box[0] if sign > 0 else other[0] - gap - box[1])
        offsets[name] = (dx, 0.0)

    def stacked(name, sign):
        box = boxes[name]
        dy = front[3] + gap - box[2] if sign > 0 else front[2] - gap - box[3]
        offsets[name] = (0.0, dy)

    third = angle == "third"
    stacked("TOP", 1 if third else -1)
    stacked("BOTTOM", -1 if third else 1)
    beside("RIGHT" if third else "LEFT", "FRONT", 1)
    beside("LEFT" if third else "RIGHT", "FRONT", -1)
    beside("REAR", "RIGHT" if third else "LEFT", 1)
    iso = boxes["ISOMETRIC"]
    rear_dx = offsets["REAR"][0]
    offsets["ISOMETRIC"] = (rear_dx + boxes["REAR"][0] - iso[0],
                            front[3] + gap - iso[2])
    return offsets


def make_drawing(shape, angle="third", gap=40.0):
    """Return (DXF document, {view name: placed bounds})."""
    views = {name: project(shape, *axes) for name, axes in VIEWS.items()}
    boxes = {name: bounds(v + h) for name, (v, h) in views.items()}
    offsets = layout(boxes, angle, gap)
    document = ezdxf.new("R2010", setup=True)
    document.units = ezdxf.units.MM
    document.header["$LTSCALE"] = 10
    document.layers.add("VISIBLE", lineweight=50)
    document.layers.add("HIDDEN", linetype="DASHED", lineweight=25)
    document.layers.add("LABELS", lineweight=25)
    space = document.modelspace()
    placed = {}
    for name, (visible, hidden) in views.items():
        dx, dy = offsets[name]
        for edge in visible:
            add_edge(space, edge, dx, dy, "VISIBLE")
        for edge in hidden:
            add_edge(space, edge, dx, dy, "HIDDEN")
        x0, x1, y0, y1 = boxes[name]
        placed[name] = (x0 + dx, x1 + dx, y0 + dy, y1 + dy)
        space.add_text(name, height=5, dxfattribs={"layer": "LABELS"}).set_placement(
            (x0 + dx, y0 + dy - 10))
    return document, placed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step_file")
    parser.add_argument("dxf_file")
    parser.add_argument("--angle", choices=("first", "third"), required=True)
    parser.add_argument("--gap", type=float, default=40.0, help="space between views, mm")
    args = parser.parse_args()
    solids = cq.importers.importStep(args.step_file).vals()
    if not solids:
        raise SystemExit("No geometry found in " + args.step_file)
    shape = cq.Compound.makeCompound(solids).wrapped
    document, placed = make_drawing(shape, args.angle, args.gap)
    document.saveas(args.dxf_file)
    for name, (x0, x1, y0, y1) in placed.items():
        print(f"{name:10s} {x1 - x0:9.2f} x {y1 - y0:9.2f} mm")


if __name__ == "__main__":
    main()
