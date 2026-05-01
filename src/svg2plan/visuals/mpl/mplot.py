from svg2plan.domains.domain import Domain
from svg2plan.visuals.mpl.calcs import (
    AnnotationPair,
    calculate_extents,
    domain_to_mpl_polygon,
)
from svg2plan.visuals.mpl.styles import AnnotationStyles, PolygonStyles

from matplotlib.axes import Axes



def add_annotations(
    annotation_pair: list[AnnotationPair],
    # style: AnnotationStyles,
    axes: Axes,
):
    style = AnnotationStyles()
    for coord, name in annotation_pair:
        axes.text(*coord.as_tuple, s=name, **style.values)
    return axes


def add_polygons(domains: list[Domain], axes: Axes):
    def update(domain):
        polygon = domain_to_mpl_polygon(domain)
        polygon.set(**style.values)
        axes.add_artist(polygon)

    style = PolygonStyles()
    for domain in domains:
        update(domain)

    return axes


def plot_domains(domains: list[Domain], axes: Axes, label=""):
    axes = add_polygons(domains, axes)

    annotation_pairs = [AnnotationPair(i.centroid, i.name) for i in domains]
    axes = add_annotations(annotation_pairs, axes)

    xlim, ylim = calculate_extents(domains)
    axes.set_xlim(xlim)
    axes.set_ylim(ylim)
    axes.set_label(label)
    return axes
