import pipecraft


def test_version_exists():
    assert hasattr(pipecraft, "__version__")
    assert pipecraft.__version__ == "0.1.0"
