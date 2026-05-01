from plotly.subplots import make_subplots
from svg2plan.actions.selection import FixLayout
from svg2plan.domains.domain import Domain, get_domains_extents
from svg2plan.generate.setup import create_domain_dict, create_domain_list
from svg2plan.placement.attract import adjust_domains
from svg2plan.visuals.plots import subplot_layout
from svg2plan.svg_reader import SVGReader
from svg2plan.constants import BASE_PATH
from plotly.graph_objects import Figure


def plot_domains(domains: list[Domain], label="") -> Figure:
    extent = get_domains_extents(domains)
    fig = make_subplots(rows=1, cols=1)
    return subplot_layout(
        fig,
        domains,
        1,
        1,
        label=label,
        xrange=extent.x.as_list,
        yrange=extent.y.as_list,
        label_shapes=True,
    )


def domains_to_plan(domains: list[Domain]):
    ad_layout = adjust_domains(create_domain_dict(domains))
    p0 = plot_domains(create_domain_list(ad_layout.domains))
    p0.show()
    fl = FixLayout(ad_layout)
    fl.run_to_completion()
    p1 = plot_domains(create_domain_list(fl.bl.layout.domains))  # type: ignore
    p1.show()


def svg_to_plan(filename):
    sv = SVGReader(BASE_PATH / "svg_imports" / filename)
    sv.run()
    domains_to_plan(create_domain_list(sv.domains))
