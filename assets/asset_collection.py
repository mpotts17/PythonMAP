import dataclasses
import functools
import logging
from typing import List

import pandas as pd

from pymap.constants import AssetType
import pymap.serializers as sr
import pymap.extern as ex
import pymap.util as ut
import pymap.secmaster as sm
from pymap.assets.base import BaseAsset
from pymap.assets.asset_resolver import AssetResolver

logger = logging.getLogger(__name__)


class AssetCollection(BaseAsset):
    ASSET_ATTRS = ["returns", "dv01"]
    SERIALIZER = sr.AssetCollectionSerializer

    def __init__(self, name: str, asset_specs: List[dataclasses.dataclass], asset_type=AssetType.COLLECTION):
        from pymap.assets.asset_fetcher import get_asset

        self.orig_assets: List[BaseAsset] = [get_asset(spec) for spec in asset_specs]
        universe = AssetCollection._combine_universe(self.orig_assets)
        snap_times = list(set([x.snap_time for x in self.orig_assets]))
        snap_time = snap_times[0] if len(snap_times) == 1 else sm.SnapTime.MULTIPLE
        super().__init__(name=name, universe=universe, asset_type=asset_type, snap_time=snap_time)

        # asset name => spec
        self.spec_map = {asset_name: AssetResolver.str_to_spec(asset_name) for asset_name in universe}

        # list these explicitely from `ASSET_ATTRS` for proper type hinting
        self.dv01 = pd.DataFrame()
        self.exploded_assets = []

    def __repr__(self) -> str:
        return f"{__class__.__name__}(name={self.name})"

    @ut.timeit(logger)
    async def build(self, start_dt=None, end_dt=None):
        for asset in self.orig_assets:
            await asset.build(start_dt=start_dt, end_dt=end_dt)

        for attr in self.ASSET_ATTRS:
            self._set_attr(attr)

        for name in self.universe:
            exploded_asset = AssetResolver.str_to_asset(name)

            for attr in self.ASSET_ATTRS:
                if hasattr(exploded_asset, attr):
                    param_df: pd.DataFrame = getattr(self, attr)
                    param_ser = param_df.get(exploded_asset.name, pd.Series(dtype=float))
                    setattr(exploded_asset, attr, param_ser)

            self.exploded_assets.append(exploded_asset)

        self.is_built = True

    @ut.timeit(logger)
    async def from_db(self, build_type=ut.BuildType.DB_USER_PREF, start_dt=None, end_dt=None, env="prod"):
        df = await self.SERIALIZER.from_db(self, build_type=build_type, start_dt=start_dt, end_dt=end_dt, env=env)

        for attr in self.ASSET_ATTRS:
            wide_df = ut.pivot(df, values=attr, columns="asset").dropna(how="all")

            if len(wide_df):
                setattr(self, attr, wide_df)
            else:
                logger.warning(f"No {attr} data found for {self}")

        self.is_built = True

    @ut.timeit(logger)
    def store(self, mode, env="prod"):
        assert self.is_built
        self.SERIALIZER.store(mode, self, env=env)

    def _set_attr(self, attr):
        df_list = []

        for asset in self.orig_assets:
            if hasattr(asset, attr):
                df_raw = getattr(asset, attr)
                df_mapped = AssetCollection._remap_asset_df(df_raw, asset)
                df_list.append(df_mapped)

        if len(df_list):
            df = pd.concat(df_list, axis=1)
            setattr(self, attr, df)

    @staticmethod
    def _combine_universe(assets: List[BaseAsset]) -> List[str]:
        universe = set()
        for asset in assets:
            names = AssetResolver.explode_asset_to_str(asset)
            for name in names:
                if name in universe:
                    raise ValueError(f"Duplicate insturment found in asset collection: {name}")
                universe.add(name)

        return sorted(list(universe))

    @staticmethod
    def _remap_asset_df(df, asset):
        map_func = functools.partial(AssetResolver.remap_instrument, asset=asset)
        new_df = df.rename(columns=map_func)
        return new_df

    async def to_cs_asset(self):
        facade: ex.AssetCollectionFacade = ex.AssetFacade.get_asset[ex.AssetCollectionFacade](
            ex.AssetType.Collection, self.name
        )
        df = AssetCollection.SERIALIZER.format_to_db_df(self)
        data = ex.to_arrow_handle(df)
        facade.load_asset_specs(ex.to_cs_list(str, list(self.spec_map.keys())))
        await ex.CSTaskWrapper.wrap_task(facade.load_tsc(data))
        return facade.get_asset()

    @staticmethod
    def from_cs_asset(cs_asset):
        facade: ex.AssetCollectionFacade = ex.AssetFacade.get_asset[ex.AssetCollectionFacade](
            ex.AssetType.Collection, cs_asset.Name
        )
        data = facade.from_asset(cs_asset)
        df = ex.cs_columnar_data_to_df(data)
        return df


class SwapBucketCollection(AssetCollection):
    ASSET_ATTRS = [
        "raw_npv",
        "raw_roll",
        "raw_carry",
        "rates",
        "roll",
        "carry",
        "rdc",
        "returns_duration",
        "returns_roll",
        "returns_carry",
        "returns_rdc",
        "returns_residual",
        "gamma_1bp",
        "gamma_10bp",
        "gamma_actual",
    ] + AssetCollection.ASSET_ATTRS

    SERIALIZER = sr.SwapBucketCollectionSerializer

    def __init__(self, name: str, asset_specs: List[dataclasses.dataclass]):
        super().__init__(name, asset_specs, asset_type=AssetType.SWAP_BUCKETS)
        self.raw_npv = pd.DataFrame()
        self.raw_roll = pd.DataFrame()
        self.raw_carry = pd.DataFrame()

        self.rates = pd.DataFrame()
        self.roll = pd.DataFrame()
        self.carry = pd.DataFrame()
        self.rdc = pd.DataFrame()

        self.gamma_1bp = pd.DataFrame()
        self.gamma_10bp = pd.DataFrame()
        self.gamma_actual = pd.DataFrame()

        self.returns_duration = pd.DataFrame()
        self.returns_roll = pd.DataFrame()
        self.returns_carry = pd.DataFrame()
        self.returns_rdc = pd.DataFrame()
        self.returns_residual = pd.DataFrame()

    async def to_cs_asset(self):
        facade: ex.SwapBucketCollectionFacade = ex.AssetFacade.get_asset[ex.SwapBucketCollectionFacade](
            ex.AssetType.SwapBucket, self.name
        )
        df = SwapBucketCollection.SERIALIZER.format_to_db_df(self)
        data = ex.to_arrow_handle(df)
        facade.load_asset_specs(ex.to_cs_list(str, list(self.spec_map.keys())))
        await ex.CSTaskWrapper.wrap_task(facade.load_tsc(data))
        return facade.get_asset()

    @staticmethod
    def from_cs_asset(cs_asset):
        facade: ex.SwapBucketCollectionFacade = ex.AssetFacade.get_asset[ex.SwapBucketCollectionFacade](
            ex.AssetType.SwapBucket, cs_asset.Name
        )
        data = facade.from_asset(cs_asset)
        df = ex.cs_columnar_data_to_df(data)
        return df
