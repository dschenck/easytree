"""
easytree: a recursive dot-styled defaultdict to read and write deeply-nested trees.
"""

__version__ = "1.0.1"

from easytree.utils import (
    freeze,
    unfreeze,
    frozen,
    seal,
    unseal,
    sealed,
)

from easytree.types import dict, list, undefined

__all__ = [
    "dict",
    "freeze",
    "frozen",
    "list",
    "seal",
    "sealed",
    "undefined",
    "unfreeze",
    "unseal",
]
