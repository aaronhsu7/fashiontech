"""Render the actual triangle edges and section segments without a GUI."""
from pathlib import Path

import numpy as np

from mesh_lab.measure import section
from mesh_lab.shapes import CASES


def paths(lines, center, scale, color, width, plan=False):
    x, y, z = lines.T
    if plan:
        u, v = x, -y
    else:
        u, v = .8*x-.6*y, -.24*x-.32*y-.9165*z
    coords = np.stack((center[0]+scale*u, center[1]+scale*v), axis=-1)
    commands = " ".join(f"M{a:.2f},{b:.2f}L{c:.2f},{d:.2f}"
                        for (a, b), (c, d) in coords.transpose(1, 0, 2))
    return f'<path d="{commands}" stroke="{color}" stroke-width="{width}" fill="none"/>'


def draw():
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 560">',
           '<rect width="1080" height="560" fill="#f6f8fb"/>',
           '<g font-family="sans-serif" text-anchor="middle" fill="#173049">',
           '<text x="540" y="32" font-size="20">EXP-001 · Mesh and horizontal section · N = 16</text>']
    for i, case in enumerate(CASES[::2]):
        x = 135 + i*270
        mesh = case.build(16)
        z = .3*case.a if case.kind == "sphere" else 0.
        perimeter, lines = section(mesh, z)
        svg.append(f'<text x="{x}" y="74">{case.kind.title()} A</text>')
        scale = 175/max(mesh.extents)
        svg.append(paths(mesh.vertices[mesh.edges_unique], (x, 200), scale, "#9caebe", .75))
        svg.append(paths(lines, (x, 200), scale, "#c43328", 2.5))
        svg.append(paths(lines, (x, 406), 132/max(mesh.extents[:2]), "#c43328", 2.5, True))
        svg.append(f'<text x="{x}" y="510">z = {100*z:g} cm · {100*perimeter:.3f} cm</text>')
    svg.append('<text x="540" y="544" font-size="13">Red lines show measured contours. '
               'Top views enlarged independently. Labels give slice elevation and perimeter.</text></g></svg>')
    return "\n".join(svg)


if __name__ == "__main__":
    Path("results").mkdir(exist_ok=True)
    Path("results/sections.svg").write_text(draw())
