from importlib.metadata import version

import news


def test_version_matches_package_metadata():
    assert news.__version__ == version("osint-spiders")
