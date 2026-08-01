from pipio.core.describe import describe
from pipio.core.describe.helpers import path_segments, ref_to_path
from pipio.core.expressions import Attr, Key
from pipio.core.primitives import let, ref


def test_path_segments_renders_named_root_and_path() -> None:
    a = ref("a")
    path = (
        Attr("firstitem"),
        Key(a.name[5]),
    )

    assert path_segments("b", path) == "ref('b').firstitem[ref('a').name[5]]"


def test_ref_to_path_renders_nested_symbolic_key() -> None:
    expression = ref("b").firstitem[ref("a").name[5]]

    assert ref_to_path(expression) == "ref('b').firstitem[ref('a').name[5]]"


def test_ref_to_path_renders_literal_keys() -> None:
    expression = ref("pages")[0]["record-id"]

    assert ref_to_path(expression) == "ref('pages')[0]['record-id']"


def test_describe_uses_ref_source(capsys) -> None:
    expression = ref("b").firstitem[ref("a").name[5]]

    describe([let(selected=expression)])

    output = capsys.readouterr().out
    assert "selected = ref('b').firstitem[ref('a').name[5]] (ref)" in output
