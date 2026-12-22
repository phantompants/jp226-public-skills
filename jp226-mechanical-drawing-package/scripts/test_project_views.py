"""Run: python scripts/test_project_views.py"""
import math

import cadquery as cq

from project_views import VIEWS, make_drawing, project

# 100 (X) x 60 (Y) x 20 (Z) plate, rounded corner at -X -Y, hole and post off centre
part = (cq.Workplane("XY").box(100, 60, 20, centered=False)
        .edges("|Z and <X and <Y").fillet(15)
        .faces(">Z").workplane(origin=(0, 0, 20)).center(70, 40).hole(10))
part = part.union(cq.Workplane("XY").box(10, 10, 30, centered=False).translate((85, 5, 20)))
shape = part.val().wrapped

SIZES = {"FRONT": (100, 50), "REAR": (100, 50), "LEFT": (60, 50),
         "RIGHT": (60, 50), "TOP": (100, 60), "BOTTOM": (100, 60)}

for angle in ("third", "first"):
    document, placed = make_drawing(shape, angle)
    for name, (width, height) in SIZES.items():
        x0, x1, y0, y1 = placed[name]
        assert math.isclose(x1 - x0, width, abs_tol=0.01), (name, x1 - x0)
        assert math.isclose(y1 - y0, height, abs_tol=0.01), (name, y1 - y0)
    front, top, right = placed["FRONT"], placed["TOP"], placed["RIGHT"]
    assert (top[2] > front[3]) == (angle == "third")
    assert (right[0] > front[1]) == (angle == "third")
    assert math.isclose(top[0], front[0], abs_tol=0.01)
    assert math.isclose(right[2], front[2], abs_tol=0.01)
    names = list(placed)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            p, q = placed[a], placed[b]
            assert p[1] <= q[0] or q[1] <= p[0] or p[3] <= q[2] or q[3] <= p[2], (a, b)

    # the only arcs in an orthographic view here are the quarter-round corner
    sweeps = []
    for arc in document.modelspace().query("ARC"):
        x, y = arc.dxf.center.x, arc.dxf.center.y
        if any(x0 <= x <= x1 and y0 <= y <= y1 for name, (x0, x1, y0, y1)
               in placed.items() if name in ("TOP", "BOTTOM")):
            sweeps.append((arc.dxf.end_angle - arc.dxf.start_angle) % 360)
    assert sweeps and all(math.isclose(s, 90, abs_tol=0.1) for s in sweeps), sweeps
    assert not document.audit().errors

# the post is on the +X side: left of centre in the rear view, right in the front view
for name, on_right in (("FRONT", True), ("REAR", False)):
    visible, hidden = project(shape, *VIEWS[name])
    boxes = [e.BoundingBox() for e in visible + hidden]
    centre = (min(b.xmin for b in boxes) + max(b.xmax for b in boxes)) / 2
    post = [b for b in boxes if b.ymax > 49]
    assert post and all((b.xmin > centre) == on_right for b in post), name

print("All view tests passed")
