from dataclasses import dataclass
from enum import Enum
from typing import List


class AssetAttribute(Enum):
    RATES = 'rates'
    RETURNS = 'returns'
    ROLL = 'roll'
    CARRY = 'carry'
    RDC = 'rdc'
    VOLS = 'vols'


class AnalyticsAttribute(Enum):
    RATE = 'rate'
    NOPV = 'npv'
    DV01 = 'dv01'
    CARRY = 'carry'
    ROLL = 'roll'
    RDC = 'rdc'


class NeutralityType(Enum):
    DV01 = 'DV01'
    VOL = 'VOL'


@dataclass
class UniverseItem:
    name: str
    universe_members: List[str]

    def __eq__(self, other: object) -> bool:
        if isinstance(other, UniverseItem):
            return self.name == other.name
        return False
