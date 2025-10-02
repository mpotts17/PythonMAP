import dataclasses
from abc import ABC
from enum import Enum
from typing import Union, Optional, Callable, Dict

import pymap.data_provider as dp
import pymap.secmaster as sm
from pymap.type_hints import StrList

from pymap.constants import AssetType
from pymap.assets.asset_enums import NeutralityType
from pymap.assets.fx import RollInstruction


@dataclasses.dataclass
class SwapSpec:
    universe: Union[Enum, StrList]
    tenors: StrList
    dp_class: dp.BaseDataProvider = dp.AnalyticsDataProviderNew
    dp_kwargs: Optional[Dict] = None
    dp_get_kwargs: Optional[Dict] = None
    pivot_func: Optional[Callable] = None  # used to support multiple tenors
    name: Optional[str] = None
    parent_name: Optional[str] = None
    snap_time: sm.SnapTime = sm.SnapTime.PYMC

    def __repr__(self):
        args = f"(name={self.name})" if self.name else ""
        return f"{__class__.__name__}{args}"


@dataclasses.dataclass
class SlopeSpec:
    universe: Union[Enum, StrList]
    tenors: StrList
    dp_class: dp.BaseDataProvider = dp.AnalyticsDataProviderNew
    dp_kwargs: Optional[Dict] = None
    dp_get_kwargs: Optional[Dict] = None
    neutrality: Optional[NeutralityType] = NeutralityType.DV01
    asset_weight_caps: Optional[Dict] = None
    name: Optional[str] = None
    parent_name: Optional[str] = None
    snap_time: sm.SnapTime = sm.SnapTime.PYMC

    def __repr__(self):
        args = f"(name={self.name})" if self.name else ""
        return f"{__class__.__name__}{args}"


@dataclasses.dataclass
class FlySpec:
    universe: Union[Enum, StrList]
    tenors: StrList
    dp_class: dp.BaseDataProvider = dp.AnalyticsDataProviderNew
    dp_kwargs: Optional[Dict] = None
    dp_get_kwargs: Optional[Dict] = None
    neutrality: Optional[NeutralityType] = NeutralityType.DV01
    asset_weight_caps: Optional[Dict] = None
    name: Optional[str] = None
    parent_name: Optional[str] = None
    snap_time: sm.SnapTime = sm.SnapTime.PYMC

    def __repr__(self):
        args = f"(name={self.name})" if self.name else ""
        return f"{__class__.__name__}{args}"


@dataclasses.dataclass
class FXSpec:
    universe: Union[Enum, StrList]
    roll_rule: RollInstruction
    name: Optional[str] = None
    parent_name: Optional[str] = None
    snap_time: sm.SnapTime = sm.SnapTime.PYMC

    def __post_init__(self):
        assert self.snap_time == sm.SnapTime.PYMC

    def __repr__(self):
        args = f"(name={self.name})" if self.name else ""
        return f"{__class__.__name__}{args}"


@dataclasses.dataclass
class AssetCollectionSpec:
    name: str
    asset_specs: list[dataclasses.dataclass]

    @classmethod
    def from_enums(cls, name, asset_configs: list[Enum]):
        asset_specs = [config.value for config in asset_configs]
        return cls(name, asset_specs)

    @classmethod
    def from_str(cls, name, asset_names: list[str]):
        from pymap.assets.asset_resolver import AssetResolver

        asset_specs = [AssetResolver.str_to_spec(name) for name in asset_names]
        return cls(name, asset_specs)


@dataclasses.dataclass
class SwapCollectionSpec:
    name: str
    asset_specs: list[dataclasses.dataclass]

    @classmethod
    def from_enums(cls, name, asset_configs: list[Enum]):
        asset_specs = [config.value for config in asset_configs]
        return cls(name, asset_specs)

    @classmethod
    def from_str(cls, name, asset_names: list[str]):
        from pymap.assets.asset_resolver import AssetResolver

        asset_specs = [AssetResolver.str_to_spec(name) for name in asset_names]
        return cls(name, asset_specs)


@dataclasses.dataclass
class BaseAssetSpec(ABC):
    universe: Union[Enum, StrList]
    name: Optional[str] = None
    parent_name: Optional[str] = None  # parent asset name (with global universe) used by from_db method

    def __repr__(self):
        args = f"(name={self.name})" if self.name else ""
        return f"{__class__.__name__}{args}"

    @staticmethod
    def from_parent(parent: Enum, **kw):
        if 'snap_time' in kw:
            assert parent.value.snap_time == kw["snap_time"]
        return dataclasses.replace(parent.value, parent_name=parent.name, **kw)

    @staticmethod
    def from_asset_type(asset_type: AssetType, **kw):
        if asset_type == AssetType.SWAP:
            return SwapSpec(**kw)
        if asset_type == AssetType.SWAP_SLP:
            return SlopeSpec(**kw)
        if asset_type == AssetType.SWAP_FLY:
            return FlySpec(**kw)
        if asset_type == AssetType.FX:
            return FXSpec(**kw)
        if asset_type == AssetType.SWAP_BUCKETS:
            return SwapCollectionSpec(**kw)
        if asset_type == AssetType.COLLECTION:
            return AssetCollectionSpec(**kw)

        raise NotImplementedError(asset_type)
