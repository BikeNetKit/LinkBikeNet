import networkx as nx
import pytest
from linkbikenet.utils import (
    _validate_parameters,
    _validate_settings,
    pair_between_largest_components,
    pair_between_largest_and_closest_components,
    pair_between_closest_components,
    find_edges_to_drop,
    link_components
)
from linkbikenet import constants, settings

constants.TOP_CLOSEST_COMPONENTS = 1

def test_validate_parameters():
    with pytest.raises(TypeError):
        _validate_parameters(city_query=7, link_strategy='largest_to_second', export_data=False, city_id=None, import_files={})
    with pytest.raises(TypeError):
        _validate_parameters(city_query='Budapest', link_strategy='test', export_data=False, city_id=None,
                             import_files={})
    with pytest.raises(TypeError):
        _validate_parameters(city_query='Budapest', link_strategy='largest_to_second', export_data=7, city_id=None,
                             import_files={})
    with pytest.raises(TypeError):
        _validate_parameters(city_query='Budapest', link_strategy='largest_to_second', export_data=False, city_id=7,
                             import_files={})
    with pytest.raises(TypeError):
        _validate_parameters(city_query='Budapest', link_strategy='largest_to_second', export_data=False, city_id=None,
                             import_files=7)

def test_validate_settings():
    constants._CRS_CALCULATIONS = 7
    with pytest.raises(TypeError):
        _validate_settings()
    constants._CRS_CALCULATIONS = 'auto'
    settings.export_file_format = 'test'
    with pytest.raises(ValueError):
        _validate_settings()
    settings.export_file_format = 'gpkg'

@pytest.fixture
def create_test_components_largest():
    G = nx.Graph()
    G.add_nodes_from([(1, {"x": 1, "y": 2}), (2, {"x": 5, "y": 6}), (3, {"x": 7, "y": 8}), (4, {"x": 10, "y": 10}), (5, {"x": 11, "y": 11}), (6, {"x": 15, "y": 20})])
    G.add_edges_from([(1, 2, {'length': 5}), (2, 3, {'length': 2}), (1, 3, {'length': 7}), (4, 5, {'length': 1})])
    wcc = [G.subgraph(c).copy() for c in sorted(nx.connected_components(G), key=lambda c: sum(
        [l[-1] for l in G.subgraph(c).copy().edges.data('length')]), reverse=True)]
    return wcc

@pytest.fixture
def create_test_graph_largest():
    G = nx.Graph()
    G.add_nodes_from([(1, {"x": 1, "y": 2}), (2, {"x": 5, "y": 6}), (3, {"x": 7, "y": 8}), (4, {"x": 10, "y": 10}), (5, {"x": 11, "y": 11}), (6, {"x": 15, "y": 20})])
    G.add_edges_from([(1, 2, {'length': 5}), (2, 3, {'length': 2}), (1, 3, {'length': 7}), (4, 5, {'length': 1})])
    G.add_edges_from([(3, 4, {'length': 1})])
    return G

@pytest.fixture
def create_validation_pair_largest():
    pair = 3,4
    return pair

def test_pair_between_largest_components(create_test_components_largest, create_test_graph_largest, create_validation_pair_largest):
    res = pair_between_largest_components(create_test_graph_largest, create_test_components_largest).iloc[0]
    assert (res.lcc_nodeid, res.comp_nodeid) == create_validation_pair_largest


@pytest.fixture
def create_test_components_nearest():
    G = nx.Graph()
    G.add_nodes_from([(1, {"x": 1, "y": 2}), (2, {"x": 5, "y": 6}), (3, {"x": 7, "y": 8}), (4, {"x": 30, "y": 30}), (5, {"x": 31, "y": 31}), (6, {"x": 10, "y": 10})])
    G.add_edges_from([(1, 2, {'length': 5}), (2, 3, {'length': 2}), (1, 3, {'length': 7}), (4, 5, {'length': 1})])
    wcc = [G.subgraph(c).copy() for c in sorted(nx.connected_components(G), key=lambda c: sum(
        [l[-1] for l in G.subgraph(c).copy().edges.data('length')]), reverse=True)]
    return wcc

@pytest.fixture
def create_validation_pair_nearest():
    pair = 3,6
    return pair

def test_pair_between_nearest_components(create_test_components_nearest, create_validation_pair_nearest):
    res = pair_between_largest_and_closest_components(create_test_components_nearest).iloc[0]
    assert (res.lcc_nodeid, res.comp_nodeid) == create_validation_pair_nearest

@pytest.fixture
def create_test_components_closest():
    G = nx.Graph()
    G.add_nodes_from([(1, {"x": 1, "y": 1}), (2, {"x": 2, "y": 2}), (3, {"x": 1, "y": 2}), (4, {"x": 30, "y": 30}), (5, {"x": 31, "y": 31}), (6, {"x": 10, "y": 10})])
    G.add_edges_from([(1, 2, {'length': 5}), (2, 3, {'length': 2}), (1, 3, {'length': 7}), (4, 5, {'length': 1})])
    wcc = [G.subgraph(c).copy() for c in sorted(nx.connected_components(G), key=lambda c: sum(
        [l[-1] for l in G.subgraph(c).copy().edges.data('length')]), reverse=True)]
    return wcc

@pytest.fixture
def create_validation_pair_closest():
    pair = 2,6
    return pair

def test_pair_between_closest_components(create_test_components_closest, create_validation_pair_closest):
    res = pair_between_closest_components(create_test_components_closest).iloc[0]
    assert (res.lcc_nodeid, res.comp_nodeid) == create_validation_pair_closest

@pytest.fixture
def create_parallel_test_graph():
    G = nx.MultiDiGraph()
    G.add_edges_from([(1, 2),(1,2), (1, 3), (2, 3)])
    attributes = {(1, 2, 0): {'highway': 'living_street', 'pbi': True},
                  (1, 2, 1): {'highway': 'living_street', 'pbi': False},
                  (1, 3, 0): {'highway': 'motorway', 'pbi': False},
                  (2, 3, 0): {'highway': 'path', 'pbi': True}}
    nx.set_edge_attributes(G, attributes)
    return G

@pytest.fixture
def create_validation_edge_list():
    edge_list = [(1, 2, 1)]
    return edge_list

def test_find_edges_to_drop(create_parallel_test_graph, create_validation_edge_list):
    assert find_edges_to_drop(create_parallel_test_graph) == create_validation_edge_list

@pytest.fixture
def linking_graphs():
    H = nx.Graph()
    H.add_edge(1, 2, length=100)
    H.add_edge(4, 5, length=50)
    H.add_edge(7, 8, length=25)

    # Coordinates for every node in H
    coords = {
        1: (0, 0),
        2: (10, 0),
        4: (30, 0),
        5: (40, 0),
        7: (60, 0),
        8: (70, 0),
    }

    nx.set_node_attributes(H, {node: {"x": x, "y": y} for node, (x, y) in coords.items()})
    G = nx.Graph()

    G.add_edge(1, 2, length=100)
    G.add_edge(4, 5, length=50)
    G.add_edge(7, 8, length=25)

    # Add connecting edges between the components
    G.add_edge(2, 3, length=20)
    G.add_edge(3, 4, length=20)
    G.add_edge(5, 6, length=10)
    G.add_edge(6, 7, length=10)

    # Coordinates for every node in G
    coords.update({3: (20, 0), 6: (50, 0)})

    nx.set_node_attributes(G, {node: {"x": x, "y": y} for node, (x, y) in coords.items()})

    return H, G

@pytest.mark.parametrize(
    "link_strategy",
    [
        "largest_to_second",
        "largest_to_closest",
        "closest_components",
    ],
)
def test_link_components(linking_graphs, link_strategy):
    H, G = linking_graphs
    original_edges = set(H.edges())
    result = link_components(link_strategy, H, G)

    assert isinstance(result, tuple)
    assert len(result) == 4

    H_result, paths_all, path_edges_all, num_comps_added = result

    assert isinstance(H_result, nx.Graph)
    assert isinstance(paths_all, list)
    assert isinstance(path_edges_all, set)
    assert isinstance(num_comps_added, list)

    # All original bicycle network edges should remain
    assert original_edges.issubset(set(H_result.edges()))

    # At least one connection should have been attempted
    assert len(paths_all) > 0
    assert len(num_comps_added) > 0

    # Each returned path should contain at least two nodes
    assert all(len(path) >= 2 for path in paths_all)

    # Each path should correspond to edges in the street network
    for path in paths_all:
        assert all(G.has_edge(u, v) for u, v in zip(path[:-1], path[1:]))

    # Each reported number of added components should be positive
    assert all(n > 0 for n in num_comps_added)
