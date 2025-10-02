import logging
import copy
import dataclasses
import itertools
from abc import ABC, abstractmethod
from enum import Enum, unique
from typing import Callable, Union, Optional, List, Dict

import numpy as np
import pandas as pd

import pymap.data_provider as dp
import pymap.secmaster as sm
import pymap.util as ut
import pymap.quant as qt
import pymap.serializers as sr
import pymap.extern as ex
from pymap.type_hints import StrList

from pymap.assets.base import BaseAsset
from pymap.constants import AssetType
from pymap_extensions import FXEngine


logger = logging.getLogger(__name__)


@dataclasses.dataclass
class RollInstruction:
    rule: str
    rule_params: Optional[Dict[str, object]] = None


class RollDateInstruction:
    def __init__(self, roll_dates, fwd_dates) -> None:
        self.fwd_dates = fwd_dates
        self.roll_dates = roll_dates


class RollDateGenerator(ABC):
    def __init__(self, name) -> None:
        self.name = name
        self.default_start = np.datetime64("2000-01-01", "D")
        self.default_end = np.datetime64("Today", "D")

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, RollDateGenerator):
            return False
        return self.name == other.name

    @abstractmethod
    def generate_roll_dates(self, start_dt=None, end_dt=None) -> RollDateInstruction:
        pass

    @classmethod
    def from_roll_rule(cls, roll_rule: RollInstruction):
        cond = (roll_rule.rule_params is not None) and ("ndays" in roll_rule.rule_params)

        if roll_rule.rule == "IMM":
            roll_date_generator = (
                NDaysBeforeIMMRollGenerator("IMM", int(roll_rule.rule_params["ndays"]))
                if cond
                else copy.deepcopy(FXRollRule.IMM.value)
            )
        elif roll_rule.rule == "MS":
            roll_date_generator = (
                NthBdayOfMonthRollGenerator("MS", int(roll_rule.rule_params["ndays"]))
                if cond
                else copy.deepcopy(FXRollRule.FIRST_OF_MONTH.value)
            )
        elif roll_rule.rule == "CM":
            cond = (roll_rule.rule_params is not None) and ("expiry" in roll_rule.rule_params)
            roll_date_generator = (
                ConstantMaturityRollGenerator("CM", roll_rule.rule_params["expiry"])
                if cond
                else copy.deepcopy(FXRollRule.CM_1M)
            )
        else:
            raise NotImplementedError(f"{roll_rule} roll rule not implemented")

        return roll_date_generator


class NthBdayOfMonthRollGenerator(RollDateGenerator):
    def __init__(self, name, nth_of_month) -> None:
        super().__init__(name)
        self.nth_of_month = nth_of_month - 1

    def generate_roll_dates(self, start_dt=None, end_dt=None) -> RollDateInstruction:
        eff_start = self.default_start if start_dt is None else pd.to_datetime(start_dt)
        eff_end = self.default_end if end_dt is None else pd.to_datetime(end_dt)
        dateset = list(pd.date_range(eff_start, eff_end, freq='MS').values.astype("datetime64[ms]"))
        if eff_end > dateset[-1]:
            stub = pd.date_range(eff_end, dateset[-1] + np.timedelta64(32, "D"), freq='MS').values.astype(
                "datetime64[ms]"
            )
            stub = [x for x in stub if eff_end < x]
            dateset.append(stub[0])
        dts = np.busday_offset(np.array(dateset, dtype="datetime64[D]"), self.nth_of_month, roll='forward').astype(
            "datetime64[ms]"
        )
        return RollDateInstruction(dts, dts)


class NDaysBeforeIMMRollGenerator(RollDateGenerator):
    imm_set = set([3, 6, 9, 12])

    def __init__(self, name, ndays_before) -> None:
        super().__init__(name)
        self.ndays_before = ndays_before * -1

    def generate_roll_dates(self, start_dt=None, end_dt=None) -> RollDateInstruction:
        eff_start = self.default_start if start_dt is None else pd.to_datetime(start_dt)
        eff_end = self.default_end if end_dt is None else pd.to_datetime(end_dt)
        dateset = pd.date_range(eff_start, eff_end, freq='WOM-3WED').values.astype("datetime64[ms]")
        dateset = [x for x in dateset if pd.to_datetime(x).month in self.imm_set]
        assert len(dateset), f"No IMM dates b/w {start_dt} and {end_dt}. Please extend date range."
        if eff_end > dateset[-1]:
            stub = pd.date_range(eff_end, dateset[-1] + np.timedelta64(100, "D"), freq='WOM-3WED').values.astype(
                "datetime64[ms]"
            )
            stub = [x for x in stub if (pd.to_datetime(x).month in self.imm_set) and eff_end < x]
            dateset.append(stub[0])
        roll_dts = np.busday_offset(
            np.array(dateset, dtype="datetime64[D]"), self.ndays_before, roll='backward'
        ).astype("datetime64[ms]")
        return RollDateInstruction(roll_dts, np.array(dateset))


class ConstantMaturityRollGenerator(RollDateGenerator):
    def __init__(self, name, expiry) -> None:
        super().__init__(name)
        self.expiry = expiry

    def generate_roll_dates(self, start_dt=None, end_dt=None) -> RollDateInstruction:
        eff_start = self.default_start if start_dt is None else pd.to_datetime(start_dt)
        eff_end = self.default_end if end_dt is None else pd.to_datetime(end_dt)
        dateset = pd.date_range(eff_start, eff_end, freq='B').values.astype("datetime64[ms]")
        fwd_dates = sm.FXExpiryResolver.get_expiry(dateset, self.expiry)
        return RollDateInstruction(dateset.astype("datetime64[ms]"), fwd_dates.astype("datetime64[ms]"))


@unique
class FXRollRule(Enum):
    IMM = NDaysBeforeIMMRollGenerator("imm", 0)
    FIRST_OF_MONTH = NthBdayOfMonthRollGenerator("first_bday_of_month", 1)
    CM_1M = ConstantMaturityRollGenerator("cm1m", "1M")


class FX(BaseAsset):
    VOL_ATTR = {"ATMVOL", "D25CVOL", "D25PVOL"}
    # bench tenor to bdays
    # TODO(dsule): deprecate this with a proper parser down the road
    BENCH_TEN_TO_BDAYS = {
        "ON": 2,
        "1W": 5,
        "2W": 10,
        "3W": 25,
        "1M": 21,
        "2M": 42,
        "3M": 63,
        "4M": 84,
        "6M": 126,
    }

    def __init__(
        self,
        universe: Enum,
        roll_rule: RollDateGenerator,
        name: str = None,
        parent_name: str = None,
        snap_time: sm.SnapTime = sm.SnapTime.PYMC,
        build_local=False,
    ):
        super().__init__(universe, AssetType.FX, name=name, parent_name=parent_name, snap_time=snap_time)
        self.fxeng: Optional[FXEngine] = None
        self.engine_is_built = False
        self.raw_frame = pd.DataFrame()
        self.fwd_curve_returns = pd.DataFrame()
        self.returns_spot = pd.DataFrame()
        self.returns_carry = pd.DataFrame()
        self.spots = pd.DataFrame()
        self.imp_vols = pd.DataFrame()
        self.spot_vols = pd.DataFrame()
        self.rdc = pd.DataFrame()
        self.roll_rule = roll_rule
        self.roll_dates = None
        self.build_local = build_local
        self.data_provider = dp.FXDataProvider()

    def __repr__(self):
        args = f"(name={self.name})" if self.name else ""
        return f"{__class__.__name__}{args}"

    @staticmethod
    def _tup_to_series(name, tup):
        dtype = tup[1].dtype if isinstance(tup[1], np.ndarray) else "object"
        ser = pd.Series(tup[1], index=ut.DateConverter.int_to_datetime(tup[0]), dtype=dtype, name=name)
        ser.index.rename("date", inplace=True)
        return ser

    @staticmethod
    def _compound_tup_to_df(tup):
        ser = pd.DataFrame(tup[1], index=ut.DateConverter.int_to_datetime(tup[0]))
        ser.index.rename("date", inplace=True)
        return ser

    @staticmethod
    def round_to_fixed_precision(ser):
        return np.round(ser, 15)

    def _process_frame(self, input_frame):
        assert self.fxeng is not None
        self.fxeng.fill_row_data(
            input_frame["ref_pair"].values,
            ut.DateConverter.datetime_to_int(input_frame["date"].values),
            ut.DateConverter.datetime_to_int(input_frame["fwd_dt"].values),
            input_frame["spot"].values,
            input_frame["forward"].values,
            input_frame["atmvol"].values,
            input_frame["d25rr"].values,
            input_frame["d25fly"].values,
            input_frame["d10rr"].values,
            input_frame["d10fly"].values,
        )

    def _build_env(self):
        self.fxeng.build_mkt_env()
        self.engine_is_built = True

    async def _build_raw_data(self, start_dt, end_dt):
        fx_list = sm.FXConventionProvider.get_all_fx_pairs()
        if self.build_local:
            return self.data_provider.build(sm.Datasource.BBG, fx_list, start_dt=start_dt, end_dt=end_dt)
        return await self.data_provider.get(sm.Datasource.BBG, fx_list, start_dt=start_dt, end_dt=end_dt)

    def _calculate_data(self, vol_halflife, start_dt, end_dt):
        self.roll_dates = self.roll_rule.generate_roll_dates(start_dt, end_dt)
        rets = []
        spot_rets = []
        fwd_curve_rets = []
        spots = []
        exp_roll_dts = ut.DateConverter.datetime_to_int(self.roll_dates.roll_dates)
        exp_fwd_dts = ut.DateConverter.datetime_to_int(self.roll_dates.fwd_dates)
        exp_start_date = ut.DateConverter.datetime_to_int(start_dt)
        exp_end_date = ut.DateConverter.datetime_to_int(end_dt)
        pair_list = self.universe
        for pair in pair_list:
            try:
                ucase_pair = pair.upper()
                pair_returns = FX.round_to_fixed_precision(
                    FX._compound_tup_to_df(
                        self.fxeng.get_total_return_detail(
                            ucase_pair,
                            exp_roll_dts,
                            exp_fwd_dts,
                            exp_start_date,
                            exp_end_date,
                        ),
                    )
                )
                pair_spot = FX.round_to_fixed_precision(
                    FX._tup_to_series(
                        pair,
                        self.fxeng.get_slice_data_simple(
                            ucase_pair,
                            "SPOT",
                            "SPOT",
                            exp_start_date,
                            exp_end_date,
                        ),
                    )
                )
                rets.append(pair_returns["lhs_all_in"].rename(ucase_pair))
                spot_rets.append(pair_returns["lhs_mtm"].rename(ucase_pair))
                fwd_curve_rets.append(pair_returns["lhs_fwd_curve"].rename(ucase_pair))
                spots.append(pair_spot)
            except Exception as e:
                logger.warning(f"unable to built return series for {pair}, failed with: {str(e)}")

        self.returns = pd.concat(rets, axis=1)
        self.fwd_curve_returns = pd.concat(fwd_curve_rets, axis=1)
        self.returns_spot = pd.concat(spot_rets, axis=1)
        self.returns_carry = self.returns - self.returns_spot
        self.spots = pd.concat(spots, axis=1)
        self.vols = qt.get_mean_zero_ewm_vol(self.returns, vol_halflife).dropna(how='all') * np.sqrt(252)
        self.spot_vols = qt.get_mean_zero_ewm_vol(self.returns_spot, vol_halflife).dropna(how='all') * np.sqrt(252)
        self.imp_vols = self.get_slice_data(pair_list, "1M", "ATMVOL")
        self.rdc = self.get_slice_data(pair_list, "3M", "CARRY")

    async def to_cs_asset(self):
        facade: ex.FXAssetFacade = ex.AssetFacade.get_asset[ex.FXAssetFacade](ex.AssetType.FX, self.name)
        df = sr.FXAssetSerializer.format_to_db_df(self)
        data = ex.to_arrow_handle(df)
        facade.load_universe(self.univ_name, ex.to_cs_list(str, self.universe))
        await ex.CSTaskWrapper.wrap_task(facade.load_tsc(data))
        return facade.get_asset()

    @staticmethod
    def from_cs_asset(cs_asset):
        facade: ex.FXAssetFacade = ex.AssetFacade.get_asset[ex.FXAssetFacade](ex.AssetType.FX, cs_asset.Name)
        data = facade.from_asset(cs_asset)
        df = ex.cs_columnar_data_to_df(data)
        return df

    def get_slice_data(self, ccy_pairs: StrList, expiry: Union[str, pd.Series], attr: str) -> pd.DataFrame:
        assert self.engine_is_built
        fx_pairs = ccy_pairs if isinstance(ccy_pairs, list) else [ccy_pairs]

        if isinstance(expiry, str):
            mkt_dates = self.returns_spot.index.values.astype("datetime64[ms]")
            fwd_dates = sm.FXExpiryResolver.get_expiry(mkt_dates, expiry)
        elif isinstance(expiry, pd.Series):
            mkt_dates = expiry.index.values.astype("datetime64[ms]")
            fwd_dates = expiry.values.astype("datetime64[ms]")
        else:
            raise NotImplementedError(f"{type()} cant be converted to mkt and fwd dates")

        exp_mkt_dates = ut.DateConverter.datetime_to_int(mkt_dates)
        exp_fwd_dates = ut.DateConverter.datetime_to_int(fwd_dates)
        all_data = []
        for pair in fx_pairs:
            ucase_pair = pair.upper()
            pair_data = FX.round_to_fixed_precision(
                FX._tup_to_series(
                    ucase_pair,
                    self.fxeng.get_slice_data(
                        ucase_pair,
                        exp_mkt_dates,
                        exp_fwd_dates,
                        attr.upper(),
                    ),
                )
            )
            all_data.append(pair_data)

        return pd.concat(all_data, axis=1, join="outer")

    def get_slices(self, ccy_pairs: StrList, expiry: Union[str, pd.Series]) -> pd.DataFrame:
        assert self.engine_is_built
        fx_pairs = ccy_pairs if isinstance(ccy_pairs, list) else [ccy_pairs]

        if isinstance(expiry, str):
            mkt_dates = self.returns_spot.index.values.astype("datetime64[ms]")
            fwd_dates = sm.FXExpiryResolver.get_expiry(mkt_dates, expiry)
        elif isinstance(expiry, pd.Series):
            mkt_dates = expiry.index.values.astype("datetime64[ms]")
            fwd_dates = expiry.values.astype("datetime64[ms]")
        else:
            raise NotImplementedError(f"{type()} cant be converted to mkt and fwd dates")
        exp_mkt_dates = ut.DateConverter.datetime_to_int(mkt_dates)
        exp_fwd_dates = ut.DateConverter.datetime_to_int(fwd_dates)
        all_data = []
        for pair in fx_pairs:
            ucase_pair = pair.upper()
            pair_data = FX._tup_to_series(
                ucase_pair,
                self.fxeng.get_slice(ucase_pair, exp_mkt_dates, exp_fwd_dates),
            )

            all_data.append(pair_data)

        return pd.concat(all_data, axis=1, join="outer")

    def _calc_short_form(self, p1: sm.FXPair, p2: sm.FXPair, expiry: Union[str, pd.Series], attr: str):
        cross_pair = f"{p1.rhs}{p2.rhs}"
        all_legs = list(set([p1.to_str(), p2.to_str(), cross_pair]))
        all_vols = self.get_slice_data(all_legs, expiry, attr)
        for leg in all_legs:
            p = sm.FXPair.from_str(leg)
            if p.lhs == p.rhs:
                all_vols[leg] = 0.0
        num = (
            np.power(all_vols[p1.to_str()], 2.0)
            + np.power(all_vols[p2.to_str()], 2.0)
            - np.power(all_vols[cross_pair], 2.0)
        )
        denom = (all_vols[p1.to_str()] * all_vols[p2.to_str()]) * 2.0
        return num / denom

    def _calc_pivot_form(self, p1: sm.FXPair, p2: sm.FXPair, expiry: Union[str, pd.Series], attr: str):
        pair_ik = f"{p2.lhs}{p1.rhs}"
        pair_mj = f"{p1.lhs}{p2.rhs}"
        pair_jk = f"{p2.rhs}{p1.rhs}"
        pair_im = f"{p2.lhs}{p1.lhs}"
        pair_ij = f"{p2.lhs}{p2.rhs}"
        pair_mk = f"{p1.lhs}{p1.rhs}"
        all_legs = list(set([pair_ik, pair_mj, pair_jk, pair_im, pair_ij, pair_mk]))
        all_vols = self.get_slice_data(all_legs, expiry, attr)
        for leg in all_legs:
            p = sm.FXPair.from_str(leg)
            if p.lhs == p.rhs:
                all_vols[leg] = 0.0
        num = (
            np.power(all_vols[pair_ik], 2.0)
            + np.power(all_vols[pair_mj], 2.0)
            - np.power(all_vols[pair_jk], 2.0)
            - np.power(all_vols[pair_im], 2.0)
        )
        denom = (all_vols[pair_ij] * all_vols[pair_mk]) * 2.0
        return num / denom

    def calculate_implied_correlation(
        self, pair1: str, pair2: str, expiry: Union[str, pd.Series], attr: str
    ) -> pd.Series:
        """
        calculates the implied correlation between pair MK, IJ
        """
        assert attr in FX.VOL_ATTR
        p1 = sm.FXPair.from_str(pair1)
        p2 = sm.FXPair.from_str(pair2)
        if p1.lhs == p2.lhs:
            res = self._calc_short_form(p1, p2, expiry, attr)
        else:
            res = self._calc_pivot_form(p1, p2, expiry, attr)
        return res.ffill()

    def build_spot_corr_mat(self, pairs, lookback) -> pd.DataFrame:
        all_spots: pd.DataFrame = self.get_slice_data(pairs, "1M", "SPOT").ffill()
        spot_rets = np.log(all_spots).diff()
        ewm_df = qt.get_ewm(spot_rets, FX.BENCH_TEN_TO_BDAYS.get(lookback.upper(), 21))
        corr_wide_df = ewm_df.corr().unstack()  # TODO put in mean zero corr here
        daily_corr_df = corr_wide_df.stack(dropna=False)
        daily_corr_df = daily_corr_df[sorted(daily_corr_df.columns)]
        daily_corr_df = daily_corr_df.rename_axis(index=['date', 'asset1'], columns='asset2')
        return daily_corr_df

    def build_implied_corr_mat(
        self, all_pairs: List[str], expiry: Union[str, pd.Series], attr: str, fill_func: Optional[Callable] = None
    ) -> pd.DataFrame:
        corr_mat_members = list(itertools.product(all_pairs, all_pairs))
        already_evaled = set()
        all_df = []
        for pair_1, pair_2 in corr_mat_members:
            if (pair_1, pair_2) in already_evaled:
                continue
            elif (pair_2, pair_1) in already_evaled:
                continue
            else:
                already_evaled.add((pair_1, pair_2))
                corr_ser = self.calculate_implied_correlation(pair_1, pair_2, expiry, attr).rename("value")
                corr_df = pd.DataFrame(corr_ser)
                corr_df['asset2'] = pair_2
                corr_df['asset1'] = pair_1
                all_df.append(corr_df.reset_index())

        corr_raw = pd.concat(all_df, ignore_index=True)

        corr_sym = corr_raw.rename(columns=dict(asset1='asset2', asset2='asset1'))
        corr_sym = corr_sym[corr_sym['asset1'] != corr_sym['asset2']]
        corr_stacked = pd.concat([corr_raw, corr_sym])
        corr = ut.pivot(corr_stacked, values='value', columns=['asset2', 'asset1'])
        corr = corr.stack(level='asset1', dropna=False)
        if fill_func is not None:
            alt_corr_mat = fill_func(all_pairs, expiry)
            corr = corr.fillna(alt_corr_mat)
        return corr[sorted(corr.columns)]

    def build_implied_cov_mat(
        self, all_pairs: List[str], expiry: Union[str, pd.Series], attr: str, fill_func: Optional[Callable] = None
    ) -> pd.DataFrame:
        corrm = self.build_implied_corr_mat(all_pairs, expiry, attr, fill_func=fill_func)
        vols = self.get_slice_data(all_pairs, expiry, attr).ffill()
        vols_stack = vols.stack().rename_axis(index=['date', 'asset1'])
        cov_df = (corrm * vols).multiply(vols_stack, axis=0)
        cov_df = cov_df.unstack().ffill().stack(dropna=False).rename_axis(columns='asset2')
        return cov_df

    async def build_fx_engine(self, start_dt, end_dt):
        if self.fxeng is None:
            self.fxeng = FXEngine()
        self.raw_frame = await self._build_raw_data(start_dt, end_dt)
        self._process_frame(self.raw_frame)
        self._build_env()

    async def _build_analytics(self, vol_halflife, start_dt, end_dt, calc_asset_data: bool):
        await self.build_fx_engine(start_dt, end_dt)
        if calc_asset_data:
            self._calculate_data(vol_halflife, start_dt, end_dt)

    @ut.timeit(logger, level=logging.DEBUG)
    async def build(self, vol_halflife=125, start_dt=None, end_dt=None):
        if self.is_built:
            return
        eff_start = (
            str(ut.to_datetime(self.data_provider.default_start_dt))
            if start_dt is None
            else str(ut.to_datetime(start_dt))
        )
        eff_end = str(ut.to_datetime(end_dt))
        await self._build_analytics(vol_halflife, eff_start, eff_end, True)
        self.is_built = True

    @ut.timeit(logger)
    def store(self, mode, env='prod'):
        assert self.is_built
        sr.FXAssetSerializer.store(mode, self, env=env)

    @ut.timeit(logger, level=logging.DEBUG)
    async def from_db(self, build_type=ut.BuildType.DB, start_dt=None, end_dt=None, env='prod'):
        df = await sr.FXAssetSerializer.from_db(self, build_type=build_type, start_dt=start_dt, end_dt=end_dt, env=env)
        self._set_attrs_from_db(sr.FXAssetSerializer.store_attrs, df)
        self.is_built = True

    def _set_attrs_from_db(self, store_attrs, df):
        for attr in store_attrs:
            wide_df = ut.pivot(df, values=attr, columns="fx_pair")
            if len(wide_df):
                setattr(self, attr, wide_df)
            else:
                logger.warning(f"No {attr} data found for {self}")
