from inspect import signature

from pipio.core import Vec, vectorize


def test_vectorize_expands_vec_argument_and_broadcasts_scalars():
    calls = []

    @vectorize
    def load_data(name: Vec[str], path: str):
        calls.append((name, path))
        return f"{path}/{name}"

    result = load_data(name=("a", "b", "c"), path="d")

    assert calls == [("a", "d"), ("b", "d"), ("c", "d")]
    assert result == ("d/a", "d/b", "d/c")


def test_vectorize_expands_vec_arguments_as_deterministic_product():
    calls = []

    @vectorize
    def load_data(name: Vec[str], convert_to: Vec[str], path: str = "d"):
        calls.append((name, convert_to, path))
        return f"{name}:{convert_to}:{path}"

    result = load_data(name=("a", "b"), convert_to=("df", "dict"))

    assert calls == [
        ("a", "df", "d"),
        ("a", "dict", "d"),
        ("b", "df", "d"),
        ("b", "dict", "d"),
    ]
    assert result == ("a:df:d", "a:dict:d", "b:df:d", "b:dict:d")


def test_vectorize_treats_string_vec_value_as_single_value():
    calls = []

    @vectorize
    def load_data(name: Vec[str]):
        calls.append(name)
        return name

    result = load_data("abc")

    assert calls == ["abc"]
    assert result == ("abc",)


def test_vectorize_preserves_original_signature_for_introspection():
    @vectorize
    def load_data(name: Vec[str], path: str | None = None):
        return name, path

    assert load_data.__name__ == "load_data"
    assert tuple(signature(load_data).parameters) == ("name", "path")
