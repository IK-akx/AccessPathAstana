from pathlib import Path

import pytest

from accesspath.osm_import import read_osm

DEMO = Path(__file__).parent / "fixtures/demo.osm"


@pytest.fixture(scope="session")
def demo():
    """Synthetic network with four ways from node 1 to node 4:
    direct with steps, north with a raised kerb, south with unknown data, long and fully described."""
    return read_osm(DEMO)[0]
