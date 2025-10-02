from enum import Enum
from abc import ABC, abstractmethod
from typing import Union, Optional

import pandas as pd

import pymap.util as ut
from pymap.constants import AssetType
from pymap.type_hints import StrList, Date
from pymap.secmaster import SnapTime


class BaseAsset(ABC):
    def __init__(
        self,
        universe: Union[Enum, StrList],
        asset_type: AssetType,
        name: Optional[str] = None,
        parent_name: Optional[str] = None,
        snap_time: SnapTime = SnapTime.PYMC,
    ):
        self.asset_type = asset_type
        self.name = name
        self.parent_name = parent_name
        self.snap_time = snap_time

        if isinstance(universe, Enum):
            self.univ_name = universe.name
            self.universe = ut.to_list(universe.value.universe_members)
        else:
            self.univ_name = None
            self.universe = ut.to_list(universe)

        self.is_built = False
        self.returns = pd.DataFrame()

    @abstractmethod
    async def build(self, start_dt: Date = None, end_dt: Date = None) -> None:
        pass

    @abstractmethod
    async def from_db(
        self,
        build_type: ut.BuildType = ut.BuildType.DB_USER_PREF,
        start_dt: Date = None,
        end_dt: Date = None,
        env: str = "prod",
    ) -> None:
        pass

    @abstractmethod
    async def to_cs_asset(self):
        pass
