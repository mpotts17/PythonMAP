import asyncio
import logging
import itertools
from collections import defaultdict
from enum import Enum
from typing import Union, Dict

import pandas as pd

import pymap.util as ut
import pymap.data_provider as dp
import pymap.secmaster as sm
import pymap.serializers as sr
import pymap.extern as ex
from pymap.type_hints import StrList

from pymap.assets.base import BaseAsset
from pymap.constants import AssetType

logger = logging.getLogger(__name__)


class FetchInfo:
    def __init__(self, src) -> None:
        self.src = src
        self.curve_descs = []
        self.fwd_starts = []
        self.tenors = []

    def append_info(self, curve_desc, tenor, fwd):
        self.curve_descs.append(curve_desc)
        self.fwd_starts.append(fwd)
        self.tenors.append(tenor)


class Swap(BaseAsset):
    def __init__(
        self,
        universe: Union[Enum, StrList],
        tenors: StrList,
        name: str = None,
        parent_name: str = None,
        dp_class: dp.BaseDataProvider = dp.AnalyticsDataProvider,
        snap_time: sm.SnapTime = sm.SnapTime.PYMC,
        dp_kwargs: Dict = None,
        dp_get_kwargs: Dict = None,
        pivot_func=None,
    ):
        super().__init__(universe, AssetType.SWAP, name=name, parent_name=parent_name, snap_time=snap_time)

        if len(ut.to_list(tenors)) > 1:
            assert pivot_func is not None, f"Must specify pivot_func with multiple tenors: {tenors}"
        self.tenors = tenors
        self.pivot_col = "asset" if pivot_func else "currency"
        self.pivot_func = pivot_func
        dp_kwargs = dp_kwargs or dict()
        self.data_provider = dp_class(**dp_kwargs)
        self.dp_get_kwargs = dp_get_kwargs or dict()

        self.raw_npv = pd.DataFrame()
        self.raw_roll = pd.DataFrame()
        self.raw_carry = pd.DataFrame()

        self.rates = pd.DataFrame()
        self.roll = pd.DataFrame()
        self.carry = pd.DataFrame()
        self.rdc = pd.DataFrame()
        self.dv01 = pd.DataFrame()
        self.gamma_1bp = pd.DataFrame()
        self.gamma_10bp = pd.DataFrame()
        self.gamma_actual = pd.DataFrame()

        self.returns_duration = pd.DataFrame()
        self.returns_roll = pd.DataFrame()
        self.returns_carry = pd.DataFrame()
        self.returns_rdc = pd.DataFrame()
        self.returns_residual = pd.DataFrame()

    def __repr__(self):
        args = f"(name={self.name})" if self.name else ""
        return f"{__class__.__name__}{args}"

    @ut.timeit(logger)
    async def build(self, start_dt=None, end_dt=None):
        analytics = await self._get_analytics(start_dt=start_dt, end_dt=end_dt)

        # check missing assets
        missing_assets = set(self.universe).difference(analytics["currency"])
        if missing_assets:
            logger.warning(f"Missing analytics for assets in the universe: {missing_assets}")

        self.raw_npv = ut.pivot(analytics, "npv", self.pivot_col)
        self.raw_roll = ut.pivot(analytics, "roll", self.pivot_col)
        self.raw_carry = ut.pivot(analytics, "carry", self.pivot_col)
        self.dv01 = ut.pivot(analytics, "dv01", self.pivot_col)
        self.gamma_1bp = ut.pivot(analytics, "gamma_1bp", self.pivot_col)
        self.gamma_10bp = ut.pivot(analytics, "gamma_10bp", self.pivot_col)
        self.gamma_actual = ut.pivot(analytics, "gamma_actual", self.pivot_col)
        self.rates = ut.pivot(analytics, "rate", self.pivot_col)

        risk_scalar = -self.dv01.shift(1).ffill()
        rdc_scalar = 10000
        # rdc is 3m forward window, divide by 91 to approximate daily, does not account for 3 day rdc over weekends
        rdc_daily_scalar = 91

        self.returns = self.raw_npv / risk_scalar
        self.roll = self.raw_roll * rdc_scalar
        self.carry = self.raw_carry * rdc_scalar
        self.rdc = self.roll + self.carry

        self.returns_duration = self.rates.ffill().diff() * -rdc_scalar
        self.returns_carry = self.carry.shift(1).ffill() / rdc_daily_scalar
        self.returns_roll = self.roll.shift(1).ffill() / rdc_daily_scalar
        self.returns_rdc = self.returns_carry + self.returns_roll
        self.returns_residual = self.returns - self.returns_duration - self.returns_rdc
        self.is_built = True

    async def to_cs_asset(self):
        facade: ex.SwapAssetFacade = ex.AssetFacade.get_asset[ex.SwapAssetFacade](ex.AssetType.Swap, self.name)
        df = sr.SwapSerializer.format_to_db_df(self)
        data = ex.to_arrow_handle(df)
        facade.load_universe(self.univ_name, ex.to_cs_list(str, self.universe))
        facade.load_tenor(self.tenors)
        await ex.CSTaskWrapper.wrap_task(facade.load_tsc(data))
        return facade.get_asset()

    @staticmethod
    def from_cs_asset(cs_asset):
        facade: ex.SwapAssetFacade = ex.AssetFacade.get_asset[ex.SwapAssetFacade](ex.AssetType.Swap, cs_asset.Name)
        data = facade.from_asset(cs_asset)
        df = ex.cs_columnar_data_to_df(data)
        return df

    @ut.timeit(logger)
    def store(self, mode, env="prod"):
        assert self.is_built
        sr.SwapSerializer.store(mode, self, env=env)

    @ut.timeit(logger, level=logging.DEBUG)
    @ut.try_catch
    async def from_db(self, build_type=ut.BuildType.DB, start_dt=None, end_dt=None, env="prod"):
        df = await sr.SwapSerializer.from_db(self, build_type=build_type, start_dt=start_dt, end_dt=end_dt, env=env)
        self._set_attrs_from_db(sr.SwapSerializer.STORE_ATTRS, df)
        self.is_built = True

    def _set_attrs_from_db(self, store_attrs, df):
        self._set_analytics_pivot_col(df)

        for attr in store_attrs:
            wide_df = ut.pivot(df, values=attr, columns=self.pivot_col)

            if len(wide_df):
                setattr(self, attr, wide_df)
            else:
                logger.warning(f"No {attr} data found for {self}")

    async def _get_analytics(self, start_dt=None, end_dt=None):
        # TODO(dgupta): support multiple turbo indices
        ccy_x_tenor = itertools.product(self.universe, ut.to_list(self.tenors))

        if isinstance(self.data_provider, dp.AnalyticsDataProvider):
            df = await self._resolve_pymap_ap(ccy_x_tenor, start_dt, end_dt)

        elif isinstance(self.data_provider, dp.AnalyticsDataProviderNew):
            df = await self._resolve_new_pymap_ap(ccy_x_tenor, start_dt, end_dt)
        elif isinstance(self.data_provider, dp.TurboSwapAnalyticsProvider):
            df = await self._resolve_turbo_ap(ccy_x_tenor, start_dt, end_dt)
        else:
            raise NotImplementedError(f"data load not implemented from {type(self.data_provider)}")
        # check data integrity

        check = (
            df.set_index(["tenor", "turbo_index"])
            .index.drop_duplicates()
            .to_frame(index=False)
            .groupby("tenor")
            .count()
        )
        assert len(check.loc[(check["turbo_index"] == 2)]) == 0, "multiple indicies found for some tenors"
        self._set_analytics_pivot_col(df)
        return df

    def _set_analytics_pivot_col(self, analytics_df):
        if self.pivot_func is not None:
            assert len(analytics_df), f"Got no analytics for {self}"
            assert self.pivot_col not in analytics_df.columns, f"{self.pivot_col} is already in analytics df!"
            analytics_df[self.pivot_col] = analytics_df.apply(self.pivot_func, axis=1)

    async def _resolve_turbo_ap(self, ccy_x_tenor, start_dt, end_dt):
        if self.snap_time is not None:
            logger.warning(f"{self.snap_time} is not respected. there is only one snaptime here")
        fi_dict = {}
        for ccy, ten in ccy_x_tenor:
            ir_desc = sm.SwapConventionProvider.get_swap_index_for_ccy_tenor(ccy, ten)
            src = sm.SwapConventionProvider.get_default_src_for_curve(ir_desc)
            res_ten = sm.Tenor(ten)
            fwd_st = "0Y" if res_ten.is_spot else res_ten.forward  # idk why turbo did a diff conv here

            if src in fi_dict:
                fi_dict[src].append_info(ir_desc, res_ten.maturity, fwd_st)
            else:
                fi = FetchInfo(src)
                fi.append_info(ir_desc, res_ten.maturity, fwd_st)
                fi_dict[src] = fi

        analytics_list = []

        for fi in fi_dict.values():
            p_analytics = self.data_provider.get(
                sm.Datasource.TURBO,
                fi.curve_descs,
                fi.tenors,
                fi.fwd_starts,
                source=fi.src,
                start_dt=start_dt,
                end_dt=end_dt,
                **self.dp_get_kwargs,
            )
            analytics_list.append(p_analytics)
        df = pd.concat(analytics_list, ignore_index=True)
        return df

    async def _resolve_pymap_ap(self, ccy_x_tenor, start_dt, end_dt):
        tenors_for_curve = defaultdict(list)

        for ccy, ten in ccy_x_tenor:
            ir_desc = sm.SwapConventionProvider.get_swap_index_for_ccy_tenor(ccy, ten)
            tenors_for_curve[ir_desc].append((ccy, ten))

        analytics_tsk = []

        for crv, ccy_ten in tenors_for_curve.items():
            ccys, tens = zip(*ccy_ten)
            partial = asyncio.create_task(
                self.data_provider.get(
                    currencies=ccys,
                    tenors=tens,
                    turbo_indicies=crv.index,
                    start_dt=start_dt,
                    end_dt=end_dt,
                    **self.dp_get_kwargs,
                )
            )
            analytics_tsk.append(partial)

        analytics_tup = await ut.cancellable_gather(*analytics_tsk)
        df = pd.concat(list(analytics_tup), ignore_index=True)
        return df

    async def _resolve_new_pymap_ap(self, ccy_x_tenor, start_dt, end_dt):
        tenors_for_curve = defaultdict(list)

        for ccy, ten in ccy_x_tenor:
            ir_desc = sm.SwapConventionProvider.get_swap_index_for_ccy_tenor(ccy, ten)
            tenors_for_curve[ir_desc].append((ccy, ten))

        analytics_tsk = []

        for crv, ccy_ten in tenors_for_curve.items():
            ccys, tens = zip(*ccy_ten)
            partial = asyncio.create_task(
                self.data_provider.get(
                    currencies=ccys,
                    tenors=tens,
                    turbo_indicies=crv.index,
                    snap_time=self.snap_time,
                    start_dt=start_dt,
                    end_dt=end_dt,
                    remap_fra_conventions=True,
                    **self.dp_get_kwargs,
                )
            )
            analytics_tsk.append(partial)

        analytics_tup = await ut.cancellable_gather(*analytics_tsk)
        df = pd.concat(list(analytics_tup), ignore_index=True)
        return df
