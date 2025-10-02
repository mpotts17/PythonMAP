import logging
from enum import Enum
from typing import Optional, Union, Dict

import pandas as pd
import numpy as np

import pymap.data_provider as dp
import pymap.serializers as sr
import pymap.util as ut
import pymap.quant as qt
import pymap.secmaster as sm
import pymap.extern as ex
from pymap.type_hints import StrList

from pymap.assets.base import BaseAsset
from pymap.constants import AssetType
from pymap.assets.swaps import Swap
from pymap.assets.asset_enums import NeutralityType


logger = logging.getLogger(__name__)


class AssetBasket(BaseAsset):
    DYNAMIC_WT_COLS = ['date', 'currency', 'tenor', 'weight', 'vol']
    RETURN_PARAMS = [
        'returns',
        'returns_duration',
        'returns_carry',
        'returns_roll',
        'returns_rdc',
        'returns_residual',
    ]
    RDC_PARAMS = ['roll', 'carry', 'rdc']
    ALL_PARAMS = RETURN_PARAMS + RDC_PARAMS + ['rates']

    def __init__(
        self,
        universe,
        asset_type,
        tenors,
        neutrality,
        asset_weights,
        anchor_leg,
        vol_halflife=125,
        name=None,
        parent_name=None,
        asset_weight_caps=None,
    ):
        super().__init__(universe, asset_type, name=name, parent_name=parent_name)

        self.tenors = tenors
        self.neutrality = neutrality
        self.is_risk_neutral = self.neutrality == NeutralityType.VOL
        self.anchor_leg = anchor_leg
        self.static_weights = asset_weights
        self.vol_halflife = vol_halflife
        self.asset_weight_caps = asset_weight_caps or dict()

        self.dynamic_weights = pd.DataFrame(columns=AssetBasket.DYNAMIC_WT_COLS)

    def __repr__(self):
        args = f"(name={self.name})" if self.name else ""
        return f"{__class__.__name__}{args}"

    @ut.timeit(logger, level=logging.DEBUG)
    async def build(self, start_dt=None, end_dt=None):
        for asset in self.static_weights.keys():
            await asset.build(start_dt=start_dt, end_dt=end_dt)

        dynamic_weights = self.get_risk_neutral_wts()
        dynamic_weights_wide = ut.pivot(dynamic_weights, 'weight', ['tenor', 'currency'])

        # sum basket params/analytics across legs
        for param in AssetBasket.ALL_PARAMS:
            basket_analytics = pd.DataFrame()

            for leg in self.static_weights:
                wtd_leg_analytics = self._get_wted_leg_analytics(leg, param, dynamic_weights_wide)
                if len(basket_analytics):
                    assert set(basket_analytics.columns) == set(wtd_leg_analytics.columns), (
                        f"Mismtached column names in basket asset legs.\n{basket_analytics.columns.tolist()}\n"
                        f"vs\n{wtd_leg_analytics.columns.tolist()}"
                    )
                    basket_analytics = basket_analytics + wtd_leg_analytics
                else:
                    basket_analytics = wtd_leg_analytics

            setattr(self, param, basket_analytics)

        self.dynamic_weights = dynamic_weights
        self.is_built = True

    def get_risk_neutral_wts(self):
        """
        Make asset weights vol neutral (assuming 0 corr b/w legs).
        """
        df = pd.DataFrame(columns=AssetBasket.DYNAMIC_WT_COLS)
        anchor_leg_vols = qt.get_ewm(self.anchor_leg.returns, self.vol_halflife).std().dropna(how='all')

        for leg, weight in self.static_weights.items():
            leg_vols = qt.get_ewm(leg.returns, self.vol_halflife).std().dropna(how='all')
            assert len(leg_vols), "Don't have sufficient history to calculate asset vols"
            wgt_cap = self.asset_weight_caps.get(leg.tenors)
            vs_leg = leg_vols if self.is_risk_neutral else anchor_leg_vols
            wts = weight * anchor_leg_vols / vs_leg
            if wgt_cap is not None:
                wts = np.minimum(wts.abs(), wgt_cap) * np.sign(wts)

            df_dict = dict(vol=leg_vols, weight=wts)
            wts = ut.merge_wide_dfs(df_dict, col_name="currency").assign(tenor=leg.tenors)
            df = pd.concat([df, wts], ignore_index=True)

        return df.sort_values(['date', 'currency', 'tenor'])

    def _get_wted_leg_analytics(self, leg, param, dynamic_weights):
        leg_analytics = getattr(leg, param)
        static_wt = self.static_weights[leg]

        if self.is_risk_neutral:
            dynamic_wt_df = dynamic_weights[leg.tenors]

            if param in AssetBasket.RETURN_PARAMS:
                df = dynamic_wt_df.shift(2) * leg_analytics
            elif param in AssetBasket.RDC_PARAMS:
                df = dynamic_wt_df * leg_analytics
            elif param == 'rates':
                df = static_wt * leg_analytics
            else:
                raise ValueError(param)
        else:
            df = static_wt * leg_analytics

        return df

    @ut.timeit(logger)
    def store(self, mode, env='prod'):
        assert self.is_built
        sr.AssetBasketSerializer.store(mode, self, env=env)

    @ut.timeit(logger, level=logging.DEBUG)
    async def from_db(self, build_type=ut.BuildType.DB_USER_PREF, start_dt=None, end_dt=None, env='prod'):
        df, dynamic_weights = await sr.AssetBasketSerializer.from_db(
            self, build_type=build_type, start_dt=start_dt, end_dt=end_dt, env=env
        )
        self._set_attrs_from_db(sr.AssetBasketSerializer.store_attrs, df)
        self.dynamic_weights = dynamic_weights
        self.is_built = True

    @staticmethod
    def get_parent_name(parent_name, tenor):
        return parent_name if parent_name is None else f"{parent_name}_{tenor}"

    def _set_attrs_from_db(self, store_attrs, df):
        for attr in store_attrs:
            wide_df = ut.pivot(df, values=attr, columns="currency")

            if len(wide_df):
                setattr(self, attr, wide_df)
            else:
                logger.warning(f"No {attr} data found for {self}")


class Slope(AssetBasket):
    def __init__(
        self,
        universe: Union[Enum, StrList],
        tenors: StrList,
        name: Optional[str] = None,
        parent_name: Optional[str] = None,
        dp_class: dp.BaseDataProvider = dp.AnalyticsDataProviderNew,
        dp_kwargs: Optional[Dict] = None,
        dp_get_kwargs: Optional[Dict] = None,
        snap_time: sm.SnapTime = sm.SnapTime.PYMC,
        neutrality: Optional[NeutralityType] = NeutralityType.DV01,
        asset_weight_caps=None,
    ):
        tenors = ut.to_list(tenors)
        assert len(tenors) == 2, f"Invalid tenors passed to slope asset: {tenors}"
        tenor1, tenor2 = tenors
        self.snap_time = snap_time
        leg1 = Swap(
            universe,
            tenor1,
            name=f"{name}_{tenor1}",
            parent_name=AssetBasket.get_parent_name(parent_name, tenor1),
            dp_class=dp_class,
            dp_kwargs=dp_kwargs,
            dp_get_kwargs=dp_get_kwargs,
            snap_time=self.snap_time,
        )
        leg2 = Swap(
            universe,
            tenor2,
            name=f"{name}_{tenor2}",
            parent_name=AssetBasket.get_parent_name(parent_name, tenor2),
            dp_class=dp_class,
            dp_kwargs=dp_kwargs,
            dp_get_kwargs=dp_get_kwargs,
            snap_time=self.snap_time,
        )
        asset_wts = {leg1: -1, leg2: 1}

        super().__init__(
            universe,
            AssetType.SWAP_SLP,
            tenors,
            neutrality,
            asset_wts,
            leg2,
            name=name,
            parent_name=parent_name,
            asset_weight_caps=asset_weight_caps,
        )
        self.tenor1 = tenor1
        self.tenor2 = tenor2
        self.short_tenor_leg_scale = pd.DataFrame()
        self.leg1 = leg1
        self.leg2 = leg2

    @ut.timeit(logger, level=logging.DEBUG)
    async def build(self, start_dt=None, end_dt=None):
        await super().build(start_dt=start_dt, end_dt=end_dt)
        short_leg = ut.filter_df(self.dynamic_weights, tenor=self.tenor1)
        self.short_tenor_leg_scale = ut.pivot(short_leg, values="weight", columns="currency")

    @ut.timeit(logger)
    def store(self, mode, env='prod'):
        assert self.is_built
        self.leg1.store(mode, env=env)
        self.leg2.store(mode, env=env)
        sr.SwapSlopeSerializer.store(mode, self, env=env)

    @ut.timeit(logger, level=logging.DEBUG)
    async def from_db(self, build_type=ut.BuildType.DB, start_dt=None, end_dt=None, env='prod'):
        df, dynamic_weights = await sr.SwapSlopeSerializer.from_db(
            self, build_type=build_type, start_dt=start_dt, end_dt=end_dt, env=env
        )
        self._set_attrs_from_db(sr.SwapSlopeSerializer.store_attrs, df)
        self.dynamic_weights = dynamic_weights
        self.is_built = True

    async def to_cs_asset(self):
        facade: ex.SwapSlopeAssetFacade = ex.AssetFacade.get_asset[ex.SwapSlopeAssetFacade](
            ex.AssetType.SwapSlope, self.name
        )
        df = sr.SwapSlopeSerializer.format_to_db_df(self)
        data = ex.to_arrow_handle(df)
        facade.load_universe(self.univ_name, ex.to_cs_list(str, self.universe))
        facade.load_tenors(self.tenors[0], self.tenors[1])
        await ex.CSTaskWrapper.wrap_task(facade.load_tsc(data))
        return facade.get_asset()

    @staticmethod
    def from_cs_asset(cs_asset):
        facade: ex.SwapSlopeAssetFacade = ex.AssetFacade.get_asset[ex.SwapSlopeAssetFacade](
            ex.AssetType.SwapSlope, cs_asset.Name
        )
        data = facade.from_asset(cs_asset)
        df = ex.cs_columnar_data_to_df(data)
        return df

    def __repr__(self):
        args = f"(name={self.name})" if self.name else ""
        return f"{__class__.__name__}{args}"


class Fly(AssetBasket):
    def __init__(
        self,
        universe: Union[Enum, StrList],
        tenors: StrList,
        name: Optional[str] = None,
        parent_name: Optional[str] = None,
        dp_class: dp.BaseDataProvider = dp.AnalyticsDataProviderNew,
        dp_kwargs: Optional[Dict] = None,
        dp_get_kwargs: Optional[Dict] = None,
        snap_time: sm.SnapTime = sm.SnapTime.PYMC,
        neutrality: Optional[NeutralityType] = NeutralityType.DV01,
        asset_weight_caps=None,
    ):
        tenors = ut.to_list(tenors)
        assert len(tenors) == 3, f"Invalid tenors passed to fly asset: {tenors}"
        tenor1, tenor2, tenor3 = tenors
        self.snap_time = snap_time
        leg1 = Swap(
            universe,
            tenor1,
            name=f"{name}_{tenor1}",
            parent_name=AssetBasket.get_parent_name(parent_name, tenor1),
            dp_class=dp_class,
            dp_kwargs=dp_kwargs,
            dp_get_kwargs=dp_get_kwargs,
            snap_time=self.snap_time,
        )
        leg2 = Swap(
            universe,
            tenor2,
            name=f"{name}_{tenor2}",
            parent_name=AssetBasket.get_parent_name(parent_name, tenor2),
            dp_class=dp_class,
            dp_kwargs=dp_kwargs,
            dp_get_kwargs=dp_get_kwargs,
            snap_time=self.snap_time,
        )
        leg3 = Swap(
            universe,
            tenor3,
            name=f"{name}_{tenor3}",
            parent_name=AssetBasket.get_parent_name(parent_name, tenor3),
            dp_class=dp_class,
            dp_kwargs=dp_kwargs,
            dp_get_kwargs=dp_get_kwargs,
            snap_time=self.snap_time,
        )
        asset_wts = {leg1: -1, leg2: 2, leg3: -1}

        super().__init__(
            universe,
            AssetType.SWAP_FLY,
            tenors,
            neutrality,
            asset_wts,
            leg2,
            name=name,
            parent_name=parent_name,
            asset_weight_caps=asset_weight_caps,
        )

        self.leg1 = leg1
        self.leg2 = leg2
        self.leg3 = leg3

    def to_cs_asset(self):
        raise NotImplementedError("not implemented in c# ask donat to add")

    @ut.timeit(logger)
    def store(self, mode, env='prod'):
        super().store(mode, env=env)
        self.leg1.store(mode, env=env)
        self.leg2.store(mode, env=env)
        self.leg3.store(mode, env=env)

    def __repr__(self):
        args = f"(name={self.name})" if self.name else ""
        return f"{__class__.__name__}{args}"
