from typing import get_args

import pipio.nodes as nodes


def test_node_union_contains_every_current_node_type():
    """Node includes every currently implemented node class exactly once."""

    expected = {
        nodes.Binding,
        nodes.BindingBlock,
        nodes.SideEffect,
        nodes.Mutate,
        nodes.Each,
        nodes.CurrentItem,
        nodes.CurrentIndex,
        nodes.WhenClause,
        nodes.When,
        nodes.SkipIf,
        nodes.Throw,
        nodes.BoundFn,
        nodes.Transform,
        nodes.Loop,
        nodes.Until,
        nodes.Repeat,
        nodes.Parallel,
        nodes.Attempt,
        nodes.Wrap,
        nodes.Log,
        nodes.Measure,
        nodes.ResultWrite,
        nodes.ResultRead,
        nodes.Result,
        nodes.Return,
        nodes.Ref,
        nodes.RefSet,
        nodes.Predicate,
        nodes.BinaryPredicate,
        nodes.StateRead,
    }

    assert set(get_args(nodes.Node)) == expected


def test_nodes_package_reexports_match_the_node_union_surface():
    """The nodes package reexports the full current node union surface."""

    exported_types = {
        getattr(nodes, name)
        for name in nodes.__all__
        if name != "Node"
    }

    assert exported_types == set(get_args(nodes.Node))
