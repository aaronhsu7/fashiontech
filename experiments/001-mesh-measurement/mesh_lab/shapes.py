"""Deterministic fixtures, centered on the origin."""
from dataclasses import dataclass
from math import cos, fsum, hypot, pi, sin

import numpy as np
import trimesh as tm


@dataclass(frozen=True)
class Case:
    kind: str
    size: str
    a: float  # half-width
    b: float  # half-depth
    h: float  # full height

    def build(self, n):
        if n not in RESOLUTIONS:
            raise ValueError("unsupported fixture resolution")
        if self.kind == "box":
            mesh = tm.creation.box(extents=[2*self.a, 2*self.b, self.h])
            for _ in range(RESOLUTIONS.index(n)):
                mesh = mesh.subdivide()
        elif self.kind == "sphere":
            t = np.linspace(-pi/2, pi/2, n//2 + 1)
            profile = self.a * np.column_stack((np.cos(t), np.sin(t)))
            profile[[0, -1], 0] = 0
            mesh = tm.creation.revolve(profile, sections=n)
        else:
            mesh = tm.creation.cylinder(radius=self.a, height=self.h, sections=n)
            mesh.apply_scale([1, self.b/self.a, 1])
        mesh.units = "m"
        mesh.metadata.update(up="+Z", front="-Y")
        return mesh

    def landmarks(self):
        z = 0 if self.kind == "sphere" else self.h/2
        if self.kind == "box":
            return [[self.a, self.b, z], [-self.a, -self.b, -z]]
        return [[self.a, 0, z], [0, self.b, z]]

    def references(self, n):
        # Ideal dimensions derive exclusively from input parameters.
        diagonal = hypot(self.a, self.b)
        if self.kind == "box":
            diagonal = hypot(2*self.a, 2*self.b, self.h)
            ideal = polygon = 4*(self.a + self.b)
        elif self.kind == "ellipse":
            ideal = ellipse_perimeter(self.a, self.b)
            # Chord at each interval midpoint, independent of triangulation.
            polygon = 2*sin(pi/n)*fsum(
                hypot(self.a*sin((2*i+1)*pi/n), self.b*cos((2*i+1)*pi/n))
                for i in range(n))
        else:
            ideal = 2*pi*self.a
            polygon = 2*n*self.a*sin(pi/n)
        return dict(width=2*self.a, depth=2*self.b, height=self.h,
                    landmark=diagonal, circumference=ideal), polygon


def ellipse_perimeter(a, b, order=64):
    x, w = np.polynomial.legendre.leggauss(order)
    theta = (x+1)*pi/4
    return float(pi * (w @ np.hypot(a*np.sin(theta), b*np.cos(theta))))


RESOLUTIONS = (8, 16, 32, 64, 128)
CASES = (
    Case("box", "A", .20, .15, 1.8), Case("box", "B", .37, .12, .65),
    Case("cylinder", "A", .15, .15, 1.2), Case("cylinder", "B", .31, .31, .45),
    Case("ellipse", "A", .2, .14, 1.1), Case("ellipse", "B", .36, .09, .73),
    Case("sphere", "A", .12, .12, .24), Case("sphere", "B", .35, .35, .70),
)
