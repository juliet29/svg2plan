from decimal import Decimal
from matplotlib.patches import Rectangle, Polygon
from dataclasses import dataclass
from typing import Literal, NamedTuple
from svg2plan.domains.domain import Coordinate, Domain
from svg2plan.domains.domain import Coord
from svg2plan.domains.range import Range


CornerEntries = Literal["NORTH_EAST", "SOUTH_EAST", "SOUTH_WEST", "NORTH_WEST"]


@dataclass
class CornerPoints:
    NORTH_EAST: Coord
    SOUTH_EAST: Coord
    SOUTH_WEST: Coord
    NORTH_WEST: Coord

    def __getitem__(self, item: CornerEntries) -> Coord:
        return getattr(self, item)

    @property
    def coord_list(self):
        # this is clock wise not counter clockwise
        # return [self.NORTH_EAST, self.SOUTH_EAST, self.SOUTH_WEST, self.NORTH_WEST]
        return [self.NORTH_EAST, self.NORTH_WEST, self.SOUTH_WEST, self.SOUTH_EAST]

    @property
    def tuple_list(self):
        return [i.as_tuple for i in self.coord_list]


def get_domain_shortcuts(domain: Domain):
    n = domain.y.max
    s = domain.y.min
    e = domain.x.max
    w = domain.x.min
    return (float(i) for i in [n, s, e, w])


def calculate_corner_points(domain: Domain) -> CornerPoints:
    n, s, e, w = get_domain_shortcuts(domain)
    return CornerPoints(
        NORTH_EAST=Coord(e, n),
        SOUTH_EAST=Coord(e, s),
        SOUTH_WEST=Coord(w, s),
        NORTH_WEST=Coord(w, n),
    )


# multidomain


def expand_range(base: Range, factor: float):
    assert factor >= 1, NotImplementedError(
        "Have not handled shrinking!"
    )  # TODO not sure about this..
    new_size = base.size * Decimal(factor)
    delta = (new_size - base.size) / 2
    return Range(base.min - delta, base.max + delta)


def compute_multirange(ranges: list[Range]):
    smallest_min = min([i.min for i in ranges])
    largest_max = max([i.max for i in ranges])
    return Range(smallest_min, largest_max)


def compute_multidomain(domains: list[Domain]):
    horz_range = compute_multirange([i.x for i in domains])
    vert_range = compute_multirange([i.y for i in domains])
    return Domain(horz_range, vert_range)


def expand_domain(domain: Domain, factor: float):
    horz_range = expand_range(domain.x, factor)
    vert_range = expand_range(domain.y, factor)
    return Domain(horz_range, vert_range)


def calculate_extents(domains: list[Domain], expansion_factor=1.1):
    total_domain = compute_multidomain(domains)
    expanded_domain = expand_domain(total_domain, factor=expansion_factor)
    return (
        expanded_domain.x.as_float_list,
        expanded_domain.y.as_float_list,
    )


def domain_to_mpl_polygon(domain: Domain):
    coords = calculate_corner_points(domain)
    return Polygon(coords.tuple_list)


class AnnotationPair(NamedTuple):
    coord: Coord
    name: str
