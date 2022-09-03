import pytest
import numpy as np

from game2048.app import *

@pytest.mark.parametrize("bs,ns,bap", [((1, 8), 2, {6: 1})])
def test_init(bs, ns, bap):
    bd = init(bs, ns, bap)
    assert isinstance(bd, np.ndarray)
    assert bd.shape == bs
    locs = np.argwhere(bd != 0.)
    assert locs.shape[0] == ns
    assert any(k in bd for k in bap.keys())


@pytest.mark.parametrize("bap", [{2:0.5, 4:0.5}])
def test_add_random(bd, bap):
    add_random(bd, bap)
    assert any(k in bd for k in bap.keys())
