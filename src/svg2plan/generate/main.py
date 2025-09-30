from random import triangular, randint, seed, choice
import shapely

from svg2plan.domains.range import InvalidRangeException
from svg2plan.svg_reader import SVGReader
from svg2plan.visuals.plots import subplot_layout
from ..domains.domain import Domain, Coordinate, get_domains_extents
from ..helpers.shapely import domains_to_shape
from ..helpers.utils import float_to_decimal, tuple_to_decimal
from plotly.subplots import make_subplots

from ..placement.attract import adjust_domains
from ..actions.leveler import level_sides
from ..actions.selection import FixLayout
from ..visuals.plotter import plot_general
from svg2plan.constants import BASE_PATH


def pick_n_domains(lims=(3, 5)) -> int:
    return randint(*lims)

def pick_float(lims:tuple):
    start, end = lims
    return float_to_decimal(triangular(start, end, start))


def pick_dimension(lims=(1, 8)):
    return pick_float(lims)


def pick_distance(lims=(0, 1)):
    return pick_float(lims)

def pick_delta():
    return randint(0,2)

def calculate_bounds(domains: list[Domain], ix):
    union = shapely.unary_union(domains_to_shape(domains))
    x_min, y_min, x_max, y_max = shapely.concave_hull(union).bounds 
    return Domain.create_domain([x_min, x_max, y_min, y_max], ix)


def pick_position(domains: list[Domain], ix):
    last = calculate_bounds(domains, ix)
    print(last)
    delta = pick_delta()
    match delta:
        case 0: # x 
            new_x = last.x.max + pick_distance()
            new_y = choice((last.y.min + pick_distance(), last.y.min - pick_distance()))
        case 1: # y 
            new_x = choice((last.x.min + pick_distance(), last.x.min - pick_distance()))
            new_y = last.y.max + pick_distance()
        case 2: # both 
            new_x = last.x.max + pick_distance()
            new_y = last.x.max + pick_distance()

    return Coordinate(new_x, new_y)
    # shape = domains_to_shape(domains)
    # convex_ext = shapely.get_exterior_ring(shape)

def create_ext(domains: list[Domain]):
    uni = shapely.unary_union(domains_to_shape(domains))
    ext = shapely.concave_hull(uni).buffer(3, cap_style="flat", join_style="bevel", quad_segs=1).exterior
    return ext

def pick_position2(domains: list[Domain], ix):
    ext = create_ext(domains)
    dist = ext.length / randint(2,8)
    res = (list(ext.interpolate(dist).coords))[0]
    x,y = tuple_to_decimal(*res)
    return Coordinate(x, y)




def generate_domains(n_domains=None, SEED=1):
    seed(SEED)
    domains: list[Domain] = []
    if not n_domains:
        n_domains = pick_n_domains()

    def create_new_domain(ix):
        # print(ix)
        if ix == 0:
            coord = Coordinate.create_coordinate(0, 0)
        else:
            coord = pick_position(domains, ix)

        x_size = pick_dimension()
        y_size = pick_dimension()

        new_domain = Domain.create_domain_from_coordinate(
            coord, x_size, y_size, str(ix)
        )

        return new_domain

    for ix in range(n_domains):
        domains.append(create_new_domain(ix))

    return domains


def plot_domains(domains: list[Domain]):
    extent = get_domains_extents(domains)
    fig = make_subplots(rows=1, cols=1)
    return subplot_layout(
        fig,
        domains,
        1,
        1,
        label="test",
        xrange=extent.x.as_list,
        yrange=extent.y.as_list,
        label_shapes=True
    )


def create_domain_dict(domains: list[Domain]):
    return {i.name:i for i in domains}

def create_domain_list(domains: dict[str, Domain]):
    return list(domains.values())





def domains_to_plan(domains: list[Domain]):
    ad_layout = adjust_domains(create_domain_dict(domains))
    p0 = plot_domains(create_domain_list(ad_layout.domains))
    p0.show()
    fl = FixLayout(ad_layout)
    fl.run_to_completion()
    p1 = plot_domains(create_domain_list(fl.bl.layout.domains)) # type: ignore
    p1.show()
    try:
        new_doms = level_sides(fl.bl.layout)
        return plot_domains(create_domain_list(new_doms)).show()
    except InvalidRangeException:
        print("Couldnt level sides.. ")
        return # fl.bl.layout.domains)


def svg_to_plan(filename):
    sv = SVGReader(BASE_PATH /"svg_imports" / filename)
    sv.run()
    domains_to_plan(create_domain_list(sv.domains))