import pipio


def test_version_exists():
    assert hasattr(pipio, "__version__")
    assert pipio.__version__ == "0.1.0"
