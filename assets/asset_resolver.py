import datetime
import functools
import itertools
import re
from abc import ABC, abstractmethod
from enum import Enum
from typing import Union, Optional, Tuple

import pandas as pd
from pydantic import BaseModel

import pymap.secmaster as sm
import pymap.util as ut
from pymap.type_hints import StrList
from pymap.assets.base import BaseAsset
from pymap.constants import AssetType
from pymap.assets.swaps import Swap
from pymap.assets.fx import RollInstruction
from pymap.assets.asset_specs import BaseAssetSpec, SwapSpec, FXSpec


class BaseDetails(BaseModel):
    name: str


class SwapDetails(BaseDetails):
    currency: str
    curve_type: str
    tenor: str
    start_dt: datetime.date
    end_dt: datetime.date
    asset_type: AssetType = AssetType.SWAP


class FXDetails(BaseDetails):
    lhs_ccy: str
    rhs_ccy: str
    quote_ccy: str
    value_dt: Optional[datetime.date]
    asset_type: AssetType = AssetType.FX


AssetDetailsType = Union[SwapDetails, FXDetails]


class AssetResolverException(Exception):
    pass


class BaseAssetResolver(ABC):
    PATTERN = None

    @classmethod
    def asset_to_str(cls, asset: BaseAsset) -> str:
        univ_name = cls._get_univ_name_from_asset(asset)
        name = cls.remap_instrument(univ_name, asset)
        return name.upper()

    @classmethod
    def str_to_asset(cls, name: str) -> BaseAsset:
        from pymap.assets.asset_fetcher import get_asset

        asset_spec = cls.str_to_spec(name)
        asset = get_asset(asset_spec)
        return asset

    @classmethod
    @abstractmethod
    def asset_to_resolver(cls, asset: BaseAsset):
        raise NotImplementedError()

    @classmethod
    @abstractmethod
    def name_to_resolver(cls, name: str):
        raise NotImplementedError()

    @classmethod
    @abstractmethod
    def explode_asset_to_str(cls, asset: BaseAsset) -> StrList:
        resolver: BaseAssetResolver = cls.asset_to_resolver(asset)
        names = resolver.explode_asset_to_str(asset)
        return names

    @classmethod
    @abstractmethod
    def str_to_spec(cls, name: str) -> BaseAssetSpec:
        resolver: BaseAssetResolver = cls.name_to_resolver(name)
        asset_spec = resolver.str_to_spec(name)
        return asset_spec

    @classmethod
    @abstractmethod
    def str_to_details(cls, name: str) -> BaseDetails:
        resolver: BaseAssetResolver = cls.name_to_resolver(name)
        details = resolver.str_to_details(name)
        return details

    @classmethod
    @abstractmethod
    def remap_instrument(cls, instrument: str, asset: BaseAsset) -> str:
        resolver: BaseAssetResolver = cls.asset_to_resolver(asset)
        name = resolver.remap_instrument(instrument, asset)
        return name

    @classmethod
    @abstractmethod
    def t2_to_str(cls, row: pd.Series) -> Optional[str]:
        resolver: BaseAssetResolver = cls.t2_to_resolver(row)
        if resolver is None:
            return

        name = resolver.t2_to_str(row)
        return name

    @classmethod
    @abstractmethod
    def t2_to_resolver(cls, row: pd.Series):
        raise NotImplementedError()

    @classmethod
    @abstractmethod
    def is_resolvable(cls, instrument: str) -> bool:
        assert cls.PATTERN is not None
        match = cls._match_pattern(instrument, cls.PATTERN, raise_exception=False)
        return match is not None

    @staticmethod
    def _get_univ_name_from_asset(asset: BaseAsset) -> str:
        if asset.univ_name:
            univ_name = asset.univ_name
        elif len(asset.universe) == 1:
            univ_name = asset.universe[0]
        else:
            raise AssetResolverException("Cannot create asset str with no `univ_name` and multiple ccys")
        return univ_name

    @staticmethod
    def _get_univ_from_str(univ: str) -> Union[Enum, StrList]:
        from pymap.assets.private import Universe

        return Universe[univ] if univ in Universe.__members__ else univ

    @staticmethod
    def _match_pattern(name, pattern, raise_exception=True):
        name = name.upper()
        res = pattern.match(name)

        if raise_exception and res is None:
            raise AssetResolverException(f"Cannot resolve asset name {name}")
        return res


class SwapResolver(BaseAssetResolver):
    ASSET_TYPE = AssetType.SWAP
    ASSET_TYPE_STR = "SW"
    PATTERN = re.compile(fr"{ASSET_TYPE_STR}_(?P<universe>\w+)_(?P<tenors>\w+)$")

    def __repr__(self) -> str:
        return __class__.__name__

    @classmethod
    @functools.lru_cache(maxsize=None)
    def str_to_spec(cls, name: str) -> SwapSpec:
        univ, tenors = cls._parse_asset_params(name)
        asset_spec = SwapSpec(
            name=name,
            universe=univ,
            tenors=tenors,
            pivot_func=cls.pivot_func,
        )
        return asset_spec

    @classmethod
    @functools.lru_cache(maxsize=None)
    def str_to_ccy(cls, name: str) -> Optional[str]:
        if not SwapResolver.is_resolvable(name):
            return

        spec = SwapResolver.str_to_spec(name)
        ccy = SwapResolver.spec_to_ccy(spec)
        return ccy

    @classmethod
    @functools.lru_cache(maxsize=None)
    def str_to_tenor(cls, name: str) -> Optional[str]:
        if not SwapResolver.is_resolvable(name):
            return

        spec = SwapResolver.str_to_spec(name)
        tenor = SwapResolver.spec_to_tenor(spec)
        return tenor

    @classmethod
    def str_to_details(cls, name: str) -> SwapDetails:
        """
        Use IMM dates for swaps
        """
        univ, tenors = cls._parse_asset_params(name)
        if len(tenors) != 1:
            raise AssetResolverException(f"Invalid tenors for {name}: {tenors}")

        tenor = sm.Tenor(tenors[0])
        curve_type = sm.SwapConventionProvider.get_swap_index_for_ccy_tenor(univ, tenor.tenor_str).index

        if tenor.fwd_months == 0:
            start_dt = ut.get_next_imm_date()
        else:
            start_dt = ut.to_date() + pd.DateOffset(months=tenor.fwd_months)
        end_dt = start_dt + pd.DateOffset(months=tenor.mat_months)

        return SwapDetails(
            name=name,
            currency=univ,
            curve_type=curve_type,
            tenor=tenor.tenor_str,
            start_dt=start_dt,
            end_dt=end_dt,
        )

    @classmethod
    def spec_to_ccy(cls, spec: SwapSpec) -> Optional[str]:
        if not isinstance(spec, SwapSpec):
            return

        ccy = spec.universe
        assert isinstance(ccy, str), f"Invalid swap spec {spec}"
        return ccy

    @classmethod
    def spec_to_tenor(cls, spec: SwapSpec) -> Optional[str]:
        if not isinstance(spec, SwapSpec):
            return

        tenors = ut.to_list(spec.tenors)
        assert len(tenors) == 1, f"Invalid swap spec {spec}"
        tenor = tenors[0]
        return tenor

    @classmethod
    def remap_instrument(cls, instrument: str, asset: Swap) -> str:
        # need to check if instrument is already a full name
        match = cls._match_pattern(instrument, cls.PATTERN, raise_exception=False)
        if match is not None:
            return instrument

        tenors = ut.to_list(asset.tenors)
        tenor_str = "X".join(tenors)
        name = f"{cls.ASSET_TYPE_STR}_{instrument}_{tenor_str}"
        return name.upper()

    @classmethod
    def explode_asset_to_str(cls, asset: Swap) -> StrList:
        instruments = itertools.product(asset.universe, ut.to_list(asset.tenors))
        names = [f"{cls.ASSET_TYPE_STR}_{ccy}_{tenor}" for ccy, tenor in instruments]
        return names

    @classmethod
    def _parse_asset_params(cls, name: str) -> tuple:
        name = name.upper()
        res = cls._match_pattern(name, cls.PATTERN)

        univ = res.group("universe")
        univ = cls._get_univ_from_str(univ)

        # TODO(dgupta): validate tenors after adding a validate method to sm.Tenor
        tenors = res.group("tenors").split("X")
        return univ, tenors

    @staticmethod
    def pivot_func(row: pd.Series):
        ut.check_missing(row.index, ["currency", "tenor"])
        name = f"{SwapResolver.ASSET_TYPE_STR}_{row['currency']}_{row['tenor']}"
        return name.upper()

    @classmethod
    @functools.lru_cache(maxsize=None)
    def t2_to_str(cls, ccy: str, tenor: str) -> str:
        name = f"{cls.ASSET_TYPE_STR}_{ccy}_{tenor}"
        return name.upper()


class FXResolver(BaseAssetResolver):
    ASSET_TYPE = AssetType.FX
    ASSET_TYPE_STR = "FX"
    PATTERN = re.compile(fr"{ASSET_TYPE_STR}_(?P<universe>\w+)_(?P<roll_rule>\w+)$")

    def __repr__(self) -> str:
        return __class__.__name__

    @classmethod
    @functools.lru_cache(maxsize=None)
    def str_to_spec(cls, name: str) -> FXSpec:
        univ, roll_instr = cls._parse_asset_params(name)
        asset_spec = FXSpec(name=name, universe=univ, roll_rule=roll_instr)
        return asset_spec

    @classmethod
    def str_to_details(cls, name: str) -> FXDetails:
        univ, roll_instr = cls._parse_asset_params(name)
        cp_str = sm.FXConventionProvider.get_cannonical_pair(univ)
        fxcp = sm.FXPair.from_str(cp_str)
        value_dt = ut.get_next_imm_date() if roll_instr.rule == "IMM" else None
        cp_name = f"{cls.ASSET_TYPE_STR}_{cp_str}_{roll_instr.rule}"

        return FXDetails(
            name=cp_name,
            lhs_ccy=fxcp.lhs,
            rhs_ccy=fxcp.rhs,
            quote_ccy=fxcp.lhs,
            value_dt=value_dt,
        )

    @classmethod
    def remap_instrument(cls, instrument: str, asset: BaseAsset) -> str:
        name = f"{cls.ASSET_TYPE_STR}_{instrument}_{asset.roll_rule.name}"
        return name.upper()

    @classmethod
    def explode_asset_to_str(cls, asset: BaseAsset) -> StrList:
        names = [f"{cls.ASSET_TYPE_STR}_{fx_pair}_{asset.roll_rule.name}".upper() for fx_pair in asset.universe]
        return names

    @classmethod
    @functools.lru_cache(maxsize=None)
    def t2_to_str(cls, ccy: str, roll_rule: str = "CM") -> str:
        name = f"{cls.ASSET_TYPE_STR}_{ccy}_{roll_rule}"
        return name.upper()

    @classmethod
    def _parse_asset_params(cls, name: str) -> Tuple[str, RollInstruction]:
        name = name.upper()
        res = cls._match_pattern(name, FXResolver.PATTERN)

        univ = res.group("universe")
        univ = cls._get_univ_from_str(univ)

        roll_rule = res.group("roll_rule")
        roll_instr = RollInstruction(roll_rule, None)
        return univ, roll_instr


class AssetResolver(BaseAssetResolver):
    ASSET_TYPE_TO_RESOLVER_MAP = {
        AssetType.SWAP: SwapResolver,
        AssetType.FX: FXResolver,
    }
    ASSET_TYPE_STR_TO_RESOLVER_MAP = {
        "SW": SwapResolver,
        "FX": FXResolver,
    }

    PATTERN = re.compile(r"(?P<asset_type>[A-Z]+)_(.*)")

    @classmethod
    def name_to_resolver(cls, name: str) -> BaseAssetResolver:
        res = cls._match_pattern(name, cls.PATTERN)
        asset_type_str = res.group("asset_type")

        if asset_type_str not in cls.ASSET_TYPE_STR_TO_RESOLVER_MAP:
            raise AssetResolverException(f"No resolver found for asset_type {asset_type_str}.")

        resolver = cls.ASSET_TYPE_STR_TO_RESOLVER_MAP[asset_type_str]
        return resolver

    @classmethod
    def t2_to_resolver(cls, row: pd.Series) -> BaseAssetResolver:
        asset_type = row["asset_type"]

        if asset_type == "INTEREST RATE SWAP":
            resolver = cls.ASSET_TYPE_STR_TO_RESOLVER_MAP["SW"]
            return resolver

    @classmethod
    def asset_to_resolver(cls, asset: BaseAsset) -> BaseAssetResolver:
        if asset.asset_type not in cls.ASSET_TYPE_TO_RESOLVER_MAP:
            raise AssetResolverException(f"No resolver found for asset_type {asset.asset_type}.")

        resolver = cls.ASSET_TYPE_TO_RESOLVER_MAP[asset.asset_type]
        return resolver
