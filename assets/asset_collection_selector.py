from typing import Callable, Union


import pymap.util as ut
from pymap.constants import AssetType
from pymap.assets.asset_collection import AssetCollection
from pymap.assets.asset_specs import BaseAssetSpec, SwapSpec, FXSpec
from pymap.assets.asset_resolver import SwapResolver


class AssetCollectionSelector:
    ASSET_TYPE_TO_SPEC = {
        AssetType.SWAP: SwapSpec,
        AssetType.FX: FXSpec,
    }

    def __init__(self, asset: AssetCollection) -> None:
        self.asset = asset

    def __repr__(self) -> str:
        return __class__.__name__

    def filter_spec(self, asset_names: list[str], func: Callable[[BaseAssetSpec], bool]) -> list[str]:
        matches = []

        for asset_name in asset_names:
            spec = self.asset.spec_map.get(asset_name)
            if spec is None:
                continue

            res = func(spec)
            if res:
                matches.append(asset_name)

        return matches

    def filter_asset_type(self, asset_names: list[str], asset_type: AssetType) -> list[str]:
        ut.check_values(asset_type, AssetCollectionSelector.ASSET_TYPE_TO_SPEC.keys())
        expected_spec = AssetCollectionSelector.ASSET_TYPE_TO_SPEC[asset_type]

        def _filter_func(spec: SwapSpec):
            return isinstance(spec, expected_spec)

        matches = self.filter_spec(asset_names, _filter_func)
        return matches

    def filter_swap_currency(self, asset_names: list[str], currency: str) -> list[str]:
        if not isinstance(currency, str):
            raise NotImplementedError(f"Currency needs to be a str: {currency}")

        def _filter_func(spec: SwapSpec):
            cand_ccy = SwapResolver.spec_to_ccy(spec)
            return cand_ccy == currency

        return self.filter_spec(asset_names, _filter_func)

    def filter_swap_tenor(self, asset_names: list[str], tenor: Union[str, Callable[[str], bool]]) -> list[str]:
        def _filter_func(spec: SwapSpec):
            cand_tenor = SwapResolver.spec_to_tenor(spec)

            if cand_tenor is None:
                return False
            elif callable(tenor):
                return tenor(cand_tenor)
            elif isinstance(tenor, str):
                return cand_tenor == tenor
            else:
                raise ValueError(f"Invalid tenor {tenor}")

        res = self.filter_spec(asset_names, _filter_func)
        return res
