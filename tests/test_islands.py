"""The mesh of an exact 2D shape keeps an island: a part that is inside a hole."""
import math

import pytest

from badcad import *
from badcad import occt


@pytest.fixture(autouse=True)
def occt_engine():
    set_engine('occt')
    yield
    set_engine('manifold')


def ring():
    # half widths 20 and 15: an area of 700
    return square(40, 40, center=True) - square(30, 30, center=True)


def disc(r, x=0, y=0):
    return circle(r=r).move(x, y)


def signed_area(loop):
    n = len(loop)
    return 0.5 * sum(loop[i][0] * loop[(i + 1) % n][1] - loop[(i + 1) % n][0] * loop[i][1] for i in range(n))


def loop_areas(shape):
    return sorted(signed_area(l) for l in occt.to_polygons(shape.occ))


def check(shape, want):
    """The shape is exact, and its exact area and its mesh area are both `want`."""
    assert shape.is_exact()
    assert occt.area2d(shape.occ) == pytest.approx(want, rel=1e-6)
    assert shape.cross_section.area() == pytest.approx(want, rel=1e-3)


def test_island_in_a_hole():
    s = ring() + disc(3)
    check(s, 700 + math.pi * 9)
    # the outline and the island are counterclockwise, the hole is clockwise
    assert loop_areas(s) == pytest.approx([-900, math.pi * 9, 1600], rel=1e-2)


def test_two_islands_in_one_hole():
    s = ring() + (disc(3, -7) + disc(2, 7))
    check(s, 700 + math.pi * (9 + 4))
    assert loop_areas(s) == pytest.approx([-900, math.pi * 4, math.pi * 9, 1600], rel=1e-2)


def test_hole_in_an_island():
    s = ring() + (disc(6) - disc(4))
    check(s, 700 + math.pi * (36 - 16))
    assert loop_areas(s) == pytest.approx([-900, -math.pi * 16, math.pi * 36, 1600], rel=1e-2)
    # one level more: an island in the hole of the island
    check(s + disc(2), 700 + math.pi * (36 - 16 + 4))


def test_union_with_a_third_island_stays_exact():
    s = ring()
    area = 700
    for r, x, y in [(3, 0, 0), (1, 10, 10), (2, -10, 10)]:
        s = s + disc(r, x, y)
        area += math.pi * r ** 2
        check(s, area)
