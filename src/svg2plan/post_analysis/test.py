import enum
from pathlib import Path

import networkx as nx
import matplotlib.pyplot as plt
from numpy import average, median

from ..constants import BASE_PATH
from .helpers import load_data_from_json, RoomFromJSON
from collections import Counter, namedtuple
import polars as pl
import altair as alt


# before: read layout.pkl,  -> size of init domains + adjacency..
# after: plan.json (configured domains => have to recompute adjacencies and make sure they are as expected...), graph.json (final graph)
# 
PATH_TO_OUTPUTS = BASE_PATH / "outputs4"
CASE_A = PATH_TO_OUTPUTS / "case_amb_b1"
CASE_B = PATH_TO_OUTPUTS / "case_bol_5"
CASE_C = PATH_TO_OUTPUTS / "case_red_b1" # check.. 
PRE_PLAN = "pre_plan.json"
POST_PLAN = "post_plan.json"

PRE_GX = "gx.json"
POST_GX = "post_gx.json"

PRE_GY = "gy.json"
POST_GY = "post_gy.json"

AreaData = namedtuple("AreaData", ["area", "perc"] )


def get_plans_from_file(path_to_input: Path, plan_name: str):
    plan_data = load_data_from_json(path_to_input, plan_name)
    lst = [RoomFromJSON(**i) for i in plan_data[0]]
    # rooms = {i.id: i for i in lst}
    return lst

def get_graph_from_file(path_to_input: Path, graph_name: str):
    graph_data = load_data_from_json(path_to_input, graph_name)
    graph = nx.node_link_graph(graph_data, link= "links")
    return graph


def plot_graph(pre_g, post_g, pos):
    fig, ax = plt.subplots()
    nx.draw_networkx_nodes(pre_g, pos, node_size=500, ax=ax)
    # nx.draw_networkx_labels(pre_g, pos, font_size=8, ax=ax)
    e1 = nx.draw_networkx_edges(pre_g, pos, width=1, style="dashed", edge_color="black", label="Initial", ax=ax)
    e2 = nx.draw_networkx_edges(post_g, pos, width=5, alpha=0.7, edge_color="green", label="Final", ax=ax)
    # fig.legend(handles=[e1, e2])
    fig.show()

def count_overlapping_edges(pre_g, post_g):
    c = Counter(list(pre_g.edges) + list(post_g.edges))
    c2 = Counter(c.values())
    print(c2)

def plot_percent_change(sorted_res):
    df = pl.DataFrame(sorted_res)
    chart = alt.Chart(df).mark_circle().encode(
        x=alt.X('area:Q', title='Room Area (m^2)'),
        y=alt.Y('perc:Q', title='Percent Change'),
        tooltip=['area', 'perc']
    ).properties(
        title='Area vs Percent Change'
    )
    
    chart.show()

    hist = alt.Chart(df).mark_bar().encode(
        alt.X("perc:Q", bin=alt.Bin(maxbins=10), title="Percent Change"),
        alt.Y("count():Q", title="Count"),
        tooltip=["count()"]
    ).properties(
        title="Histogram of Percent Change"
    )
    
    hist.show()



def test(case=CASE_A):
    pre_rooms = get_plans_from_file(case, PRE_PLAN)
    post_rooms = get_plans_from_file(case, POST_PLAN)
    res = [AreaData(pre.area, (abs(post.area - pre.area)/pre.area)*100) for pre,post in zip(pre_rooms, post_rooms)] # TODO weight by percentage of area the room takes up.. 
    sorted_res = sorted(res, key=lambda x: x.area, reverse=True)
    # plot_percent_change(sorted_res)
    # print(sorted_res)
    # print(average(res))
    print(median([res.perc for res in sorted_res]))

    pos = {pre.label:(float(pre.top), float(pre.left)) for pre in pre_rooms}

    gx, gy = get_graph_from_file(case, PRE_GX), get_graph_from_file(case, PRE_GY)
    pre_g =  nx.compose(gx, gy)

    post_gx, post_gy = get_graph_from_file(case, POST_GX), get_graph_from_file(case, POST_GY)
    post_g = nx.compose(post_gx, post_gy)
    plot_graph(pre_g, post_g, pos)
    count_overlapping_edges(pre_g, post_g)

    return sorted_res


def all_cases():
    print("\nCASE A")
    res_a = test(CASE_A)
    print("\nCASE B")
    res_b = test(CASE_B)
    print("\nCASE C")
    res_c = test(CASE_C)
    res_f = res_a + res_b + res_c
    plot_percent_change(res_f)
