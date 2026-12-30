"""
DiffPrivacy.noise_add drew its Laplace noise from np.random.default_rng(seed=42), so every
request added exactly the same noise. Anyone can regenerate that noise and subtract it to get
the original values back, which removes the privacy the noise is meant to give.
"""
import sys
from unittest.mock import MagicMock

import numpy as np

for name in ("diffprivlib", "diffprivlib.mechanisms", "diffprivlib.mechanisms.binary",
             "diffprivlib.mechanisms.laplace", "diffprivlib.mechanisms.gaussian",
             "diffprivlib.mechanisms.snapping"):
    sys.modules.setdefault(name, MagicMock())

from privacy.service.diffrentialPrivacy import DiffPrivacy

SALARIES = [52000.0, 61000.5, 47000.25, 75000.0, 58000.75]


class _Column:
    """The small part of a pandas column that noise_add uses (pandas is mocked in this suite)."""

    def __init__(self, values):
        self.values = np.asarray(values, dtype=float)
        self.dtypes = self.values.dtype.name

    def __iadd__(self, other):
        return _Column(self.values + other)


class _Frame:
    def __init__(self, values):
        self.column = _Column(values)

    def __len__(self):
        return len(self.column.values)

    def __getitem__(self, name):
        return self.column

    def __setitem__(self, name, column):
        self.column = column


def _noisy():
    df = _Frame(SALARIES)
    DiffPrivacy.noise_add(df, "salary")
    return df.column.values


def test_noise_is_different_on_every_request():
    assert not np.array_equal(_noisy(), _noisy())


def test_original_values_cannot_be_recovered_with_the_old_seed():
    seed_42_noise = np.random.default_rng(seed=42).laplace(loc=0, scale=1.0, size=len(SALARIES))
    recovered = _noisy() - seed_42_noise
    assert not np.allclose(recovered, SALARIES)
