from dataclasses import dataclass
from decimal import Decimal
from typing import Callable
from shapely import LineString

from svg2plan.helpers.utils import tuple_to_decimal

from ..constants import ROUNDING_LIM


class InvalidRangeException(Exception):
    pass


@dataclass(frozen=True)
class nonDecimalRange:
    min: float
    max: float

    def toRange(self):
        return Range(Decimal(self.min), Decimal(self.max))


@dataclass(frozen=True)
class Range:
    min: Decimal
    max: Decimal

    def __post_init__(self):
        if not self.min <= self.max:
            raise InvalidRangeException

    def __repr__(self) -> str:
        return f"[{self.min}-{self.max}]"

    def __getitem__(self, i):
        return getattr(self, i)
    
    @property
    def midpoint(self):
        return (self.min + self.max) / 2

    @property
    def size(self):
        return self.max - self.min

    @property
    def line_string(self):
        # 'projected' on to x axis
        return LineString([[self.min, 0], [self.max, 0]])
    
    @property
    def as_list(self):
        return [self.min, self.max]
    
    @property
    def as_float_list(self):
        return (float(self.min), float(self.max))

    def is_intersecting_shapely(self, other):
        are_related = not self.line_string.disjoint(other.line_string)
        # touches returns true if the ONLY points share are on the boundary... 
        are_insides_related = not self.line_string.touches(other.line_string) 
        return are_related and are_insides_related

    def contains(self, other):
        return self.min <= other.min and self.max >= other.max

    def is_strictly_smaller(self, other):
        return other.min >= self.max

    def is_strictly_larger(self, other):
        return other.max <= self.min

    def is_larger(self, other):
        return self.min >= other.max

    def is_smaller(self, other):
        return self.max <= other.min

    def is_overlapping_and_larger(self, other):
        return self.max > other.max and other.min <= self.min <= other.max

    def is_overlapping_and_smaller(self, other):
        return self.min < other.min and other.min <= self.max <= other.max

    def __lt__(self, other):
        return self.is_overlapping_and_smaller(other)

    def compare_ranges(self, other, consider_overlap=False):
        if self.is_smaller(other):
            return ComparedRange(Lesser=self, Greater=other)
        elif self.is_larger(other):
            return ComparedRange(Lesser=other, Greater=self)
        else:
            if consider_overlap:
                if self.is_overlapping_and_smaller(other):
                    return ComparedRange(Lesser=self, Greater=other)
                elif self.is_overlapping_and_larger(other):
                    return ComparedRange(Lesser=other, Greater=self)
            return ComparedRange(Lesser=None, Greater=None)

    def get_other_side(self, side: str):
        [other_side] = set(self.__annotations__.keys()).difference({side})
        return other_side
    
    def update_side(self, side:str, val):
        assert side == "min" or side == "max"
        if side == "min":
            return self.__class__(val, self.max)
        else:
            return self.__class__(self.min, val)

    def modify(self, fx: Callable[[Decimal], Decimal]):
        return self.__class__(fx(self.min), fx(self.max))
    

    @classmethod
    def create_range(cls, a: float, b: float):
        return cls(*tuple_to_decimal(a,b))
    
    @classmethod
    def recreate_range(cls, a: str, b: str):
        # TODO investigate why no round? 
        def fx(x):
            return Decimal(x)
        return cls(fx(a), fx(b))


@dataclass
class ComparedRange:
    Lesser: Range | None
    Greater: Range | None

    def __repr__(self) -> str:
        return f"(Lesser={self.Lesser}, Greater={self.Greater})"

    def is_empty(self):
        if not self.Lesser and not self.Greater:
            return True
