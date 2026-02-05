"""Contract interaction modules."""

from .diamond3 import Diamond3Contract
from .aave_v3 import AaveV3Protocol
from .compound_v3 import CompoundV3Protocol

__all__ = [
    "Diamond3Contract",
    "AaveV3Protocol",
    "CompoundV3Protocol",
]
