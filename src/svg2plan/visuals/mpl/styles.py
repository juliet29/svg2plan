
from typing import Literal, TypedDict


from dataclasses import dataclass, field

FontSize = Literal[
    "xx-small", "x-small", "small", "medium", "large", "x-large", "xx-large"
]

NormedColor = tuple[float, float, float, float]

Color = (
    Literal["navy", "deepskyblue", "gray", "snow", "saddlebrown", "white", "black", "blue"]
    | NormedColor
)
LineStyle = Literal[
    "-",
    "--",
    "-.",
    ":",
]

@dataclass
class PlotStyles:
    @property
    def values(self):
        return self.__dict__

class BoundingBox(TypedDict):
    boxstyle: str
    ec: Color
    fc: Color
    alpha: int


@dataclass
class AnnotationStyles(PlotStyles):
    bbox: BoundingBox = field(
        default_factory=lambda: {
            "boxstyle": "round,pad=0.2",
            "ec": "black",
            "fc": "white",
            "alpha": 1,
        }
    )
    fontsize: FontSize = "xx-small"
    horizontalalignment: Literal["left", "center", "right"] = "center"
    verticalalignment: Literal["top", "center", "baseline", "bottom"] = "center"
    rotation: Literal["vertical"] | None = None
    zorder = 10


@dataclass
class PolygonStyles(PlotStyles):
    fill: bool = True
    color: Color = "blue"  # TODO check this..
    edgecolor: Color = "black"
    alpha: float = 0.5
    linewidth: int = 3
    zorder: int = 0


