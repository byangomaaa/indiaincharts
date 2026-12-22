from pathlib import Path

import pytest

DATA = Path(__file__).resolve().parents[2] / "data"


@pytest.fixture
def data_dir() -> Path:
    return DATA

FROZEN = Path(__file__).resolve().parent / "fixtures" / "data-frozen"


@pytest.fixture
def frozen_dir() -> Path:
    return FROZEN
