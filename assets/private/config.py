from enum import unique

import pymap.data_provider as dp
import pymap.util as ut
import pymap.secmaster as sm
from pymap.assets.asset_enums import NeutralityType
from pymap.assets.asset_resolver import SwapResolver
from pymap.assets.fx import RollInstruction
from pymap.assets.asset_specs import (
    BaseAssetSpec,
    SwapSpec,
    SlopeSpec,
    FlySpec,
    FXSpec,
    AssetCollectionSpec,
    SwapCollectionSpec,
)
from pymap.assets.private.universe import Universe

FWD_TENORS = [
    '1Y',
    '1Y1Y',
    '2Y1Y',
    '3Y1Y',
    '4Y1Y',
    '5Y2Y',
    '7Y3Y',
    '10Y10Y',
]

FWD_TENORS_NEW = [
    '3M',
    '3M3M',
    '6M3M',
    '9M3M',
    '1Y1Y',
    '2Y1Y',
    '3Y1Y',
    '4Y1Y',
    '5Y2Y',
    '7Y3Y',
    '10Y10Y',
]

FWD_TENORS_TRADED = [
    '1Y',
    '1Y1Y',
    '2Y1Y',
    '3Y1Y',
    '4Y1Y',
    '5Y5Y',
    '10Y10Y',
]

DEFAULT_SW_SPECS = dict(
    dp_get_kwargs=dict(splice_mode=dp.SwapSpliceMode.BASIS_STITCH, surpress_warn=True),
)


# only global assets are stored in DB!
# TODO(dsule|dgupta): make name mandetory on spec
@unique
@ut.check_dataclass_enum_name
class AssetConfigGlobal(ut.EnumConfig):
    # outrights
    GLOBAL_SW_2Y = SwapSpec(universe=Universe.GLOBAL, tenors='2Y', name="GLOBAL_SW_2Y", **DEFAULT_SW_SPECS)
    GLOBAL_SW_5Y = SwapSpec(universe=Universe.GLOBAL, tenors='5Y', name="GLOBAL_SW_5Y", **DEFAULT_SW_SPECS)
    GLOBAL_SW_5Y_ASMC = SwapSpec(
        universe=Universe.GLOBAL, tenors='5Y', snap_time=sm.SnapTime.ASMC, name="GLOBAL_SW_5Y_ASMC", **DEFAULT_SW_SPECS
    )
    GLOBAL_SW_5Y_AUMC = SwapSpec(
        universe=Universe.GLOBAL, tenors='5Y', snap_time=sm.SnapTime.AUMC, name="GLOBAL_SW_5Y_AUMC", **DEFAULT_SW_SPECS
    )
    GLOBAL_SW_5Y_EURMC = SwapSpec(
        universe=Universe.GLOBAL,
        tenors='5Y',
        snap_time=sm.SnapTime.EURMC,
        name="GLOBAL_SW_5Y_EURMC",
        **DEFAULT_SW_SPECS,
    )
    GLOBAL_SW_10Y = SwapSpec(universe=Universe.GLOBAL, tenors='10Y', name="GLOBAL_SW_10Y", **DEFAULT_SW_SPECS)
    GLOBAL_SW_5Y5Y = SwapSpec(universe=Universe.GLOBAL, tenors='5Y5Y', name="GLOBAL_SW_5Y5Y", **DEFAULT_SW_SPECS)
    GLOBAL_SW_3Y2Y = SwapSpec(universe=Universe.GLOBAL, tenors='3Y2Y', name="GLOBAL_SW_3Y2Y", **DEFAULT_SW_SPECS)
    GLOBAL_SW_2Y3Y = SwapSpec(universe=Universe.GLOBAL, tenors='2Y3Y', name="GLOBAL_SW_2Y3Y", **DEFAULT_SW_SPECS)
    GLOBAL_SW_4Y1Y = SwapSpec(universe=Universe.GLOBAL, tenors='4Y1Y', name="GLOBAL_SW_4Y1Y", **DEFAULT_SW_SPECS)
    GLOBAL_SW_1Y1Y = SwapSpec(universe=Universe.GLOBAL, tenors='1Y1Y', name="GLOBAL_SW_1Y1Y", **DEFAULT_SW_SPECS)
    GLOBAL_SW_2Y1Y = SwapSpec(universe=Universe.GLOBAL, tenors='2Y1Y', name="GLOBAL_SW_2Y1Y", **DEFAULT_SW_SPECS)

    # slopes
    GLOBAL_SW_RN_5x10 = SlopeSpec(
        universe=Universe.GLOBAL,
        tenors=['5Y', '10Y'],
        neutrality=NeutralityType.VOL,
        asset_weight_caps={"5Y": 1.5},
        name="GLOBAL_SW_RN_5x10",
        **DEFAULT_SW_SPECS,
    )
    GLOBAL_SW_RN_2x5 = SlopeSpec(
        universe=Universe.GLOBAL_LIVE,
        tenors=['2Y', '5Y'],
        neutrality=NeutralityType.VOL,
        name="GLOBAL_SW_RN_2x5",
        **DEFAULT_SW_SPECS,
    )

    GLOBAL_SW_RN_2x10 = SlopeSpec(
        universe=Universe.GLOBAL,
        tenors=['2Y', '10Y'],
        neutrality=NeutralityType.VOL,
        name="GLOBAL_SW_RN_2x10",
        **DEFAULT_SW_SPECS,
    )
    GLOBAL_SW_2x5 = SlopeSpec(
        universe=Universe.GLOBAL,
        tenors=['2Y', '5Y'],
        name="GLOBAL_SW_2x5",
        **DEFAULT_SW_SPECS,
    )
    GLOBAL_SW_5x10 = SlopeSpec(
        universe=Universe.GLOBAL,
        tenors=['5Y', '10Y'],
        name="GLOBAL_SW_5x10",
        **DEFAULT_SW_SPECS,
    )

    GLOBAL_SW_3Y2Yx5Y2Y = SlopeSpec(
        universe=Universe.GLOBAL,
        tenors=['3Y2Y', '5Y2Y'],
        name="GLOBAL_SW_3Y2Yx5Y2Y",
        **DEFAULT_SW_SPECS,
    )

    GLOBAL_SW_2Y1Yx4Y1Y = SlopeSpec(
        universe=Universe.GLOBAL,
        tenors=['2Y1Y', '4Y1Y'],
        name="GLOBAL_SW_2Y1Yx4Y1Y",
        **DEFAULT_SW_SPECS,
    )

    GLOBAL_SW_3Y2Yx5Y5Y = SlopeSpec(
        universe=Universe.GLOBAL,
        tenors=['3Y2Y', '5Y5Y'],
        name="GLOBAL_SW_3Y2Yx5Y5Y",
        **DEFAULT_SW_SPECS,
    )
    GLOBAL_SW_5Y2Yx7Y3Y = SlopeSpec(
        universe=Universe.GLOBAL,
        tenors=['5Y2Y', '7Y3Y'],
        name="GLOBAL_SW_5Y2Yx7Y3Y",
        **DEFAULT_SW_SPECS,
    )

    GLOBAL_SW_3Y2Yx7Y3Y = SlopeSpec(
        universe=Universe.GLOBAL,
        tenors=['3Y2Y', '7Y3Y'],
        name="GLOBAL_SW_3Y2Yx7Y3Y",
        **DEFAULT_SW_SPECS,
    )
    GLOBAL_SW_4Y1Yx7Y3Y = SlopeSpec(
        universe=Universe.GLOBAL,
        tenors=['4Y1Y', '7Y3Y'],
        name="GLOBAL_SW_4Y1Yx7Y3Y",
        **DEFAULT_SW_SPECS,
    )

    GLOBAL_SW_1Y1Yx4Y1Y = SlopeSpec(
        universe=Universe.GLOBAL,
        tenors=['1Y1Y', '4Y1Y'],
        name="GLOBAL_SW_1Y1Yx4Y1Y",
        **DEFAULT_SW_SPECS,
    )

    GLOBAL_SW_1Y2Yx3Y2Y = SlopeSpec(
        universe=Universe.GLOBAL,
        tenors=['1Y2Y', '3Y2Y'],
        name="GLOBAL_SW_1Y2Yx3Y2Y",
        **DEFAULT_SW_SPECS,
    )

    GLOBAL_SW_1Y1Yx3Y1Y = SlopeSpec(
        universe=Universe.GLOBAL,
        tenors=['1Y1Y', '3Y1Y'],
        name="GLOBAL_SW_1Y1Yx3Y1Y",
        **DEFAULT_SW_SPECS,
    )

    GLOBAL_SW_1Y1Yx2Y1Y = SlopeSpec(
        universe=Universe.GLOBAL,
        tenors=['1Y1Y', '2Y1Y'],
        name="GLOBAL_SW_1Y1Yx2Y1Y",
        **DEFAULT_SW_SPECS,
    )
    GLOBAL_SW_1Yx1Y1Y = SlopeSpec(
        universe=Universe.GLOBAL,
        tenors=['1Y', '1Y1Y'],
        name="GLOBAL_SW_1Yx1Y1Y",
        **DEFAULT_SW_SPECS,
    )
    GLOBAL_SW_1Yx2Y = SlopeSpec(
        universe=Universe.GLOBAL,
        tenors=['1Y', '2Y'],
        name="GLOBAL_SW_1Yx2Y",
        **DEFAULT_SW_SPECS,
    )
    # flies
    GLOBAL_SW_2x5x10 = FlySpec(
        universe=Universe.GLOBAL,
        tenors=['2Y', '5Y', '10Y'],
        name="GLOBAL_SW_2x5x10",
        **DEFAULT_SW_SPECS,
    )
    GLOBAL_SW_RN_2x5x10 = FlySpec(
        universe=Universe.GLOBAL,
        tenors=['2Y', '5Y', '10Y'],
        neutrality=NeutralityType.VOL,
        name="GLOBAL_SW_RN_2x5x10",
        **DEFAULT_SW_SPECS,
    )

    # FX
    GLOBAL_FX_DX_IMM = FXSpec(universe=Universe.GLOBAL_FX_DX, roll_rule=RollInstruction("IMM"), name="GLOBAL_FX_DX_IMM")
    GLOBAL_FX_DX_CM1M = FXSpec(
        universe=Universe.GLOBAL_FX_DX, roll_rule=RollInstruction("CM", {"expiry": "1M"}), name="GLOBAL_FX_DX_CM1M"
    )
    GLOBAL_FX_EURX_IMM = FXSpec(
        universe=Universe.GLOBAL_FX_EURX, roll_rule=RollInstruction("IMM"), name="GLOBAL_FX_EURX_IMM"
    )
    GLOBAL_FX_CP_IMM = FXSpec(universe=Universe.GLOBAL_FX_CP, roll_rule=RollInstruction("IMM"), name="GLOBAL_FX_CP_IMM")

    # Collections
    GLOBAL_BUCKETED_FWD = AssetCollectionSpec(
        name="GLOBAL_BUCKETED_FWD",
        asset_specs=[
            SwapSpec(
                universe=Universe.RISK_MODEL,
                tenors=FWD_TENORS,
                pivot_func=SwapResolver.pivot_func,
                **DEFAULT_SW_SPECS,
            ),
            GLOBAL_FX_DX_CM1M,
        ],
    )
    GLOBAL_BUCKETED_FWD_NEW = AssetCollectionSpec(
        name="GLOBAL_BUCKETED_FWD_NEW",
        asset_specs=[
            SwapSpec(
                universe=Universe.RISK_MODEL,
                tenors=FWD_TENORS_NEW,
                pivot_func=SwapResolver.pivot_func,
                **DEFAULT_SW_SPECS,
            ),
            GLOBAL_FX_DX_CM1M,
        ],
    )
    GLOBAL_BUCKETED_FWD_TRADED = SwapCollectionSpec(
        name="GLOBAL_BUCKETED_FWD_TRADED",
        asset_specs=[
            SwapSpec(
                universe=Universe.GLOBAL_FWD_CRVS_LIVE,
                tenors=FWD_TENORS_TRADED,
                pivot_func=SwapResolver.pivot_func,
                **DEFAULT_SW_SPECS,
            ),
        ],
    )


@unique
@ut.check_dataclass_enum_name
class AssetConfigProd(ut.EnumConfig):
    # outrights
    GLOBAL_SW_5Y = AssetConfigGlobal.GLOBAL_SW_5Y
    GLOBAL_SW_5Y_LIVE = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y, universe=Universe.GLOBAL_XMKT_LIVE, name="GLOBAL_SW_5Y_LIVE"
    )
    GLOBAL_SW_5Y_LIVE_PLUS = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y, universe=Universe.GLOBAL_XMKT_LIVE_PLUS, name="GLOBAL_SW_5Y_LIVE_PLUS"
    )
    GLOBAL_SW_RV_LIVE = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y, universe=Universe.GLOBAL_RV_LIVE, name="GLOBAL_SW_RV_LIVE"
    )
    USDBLOC_SW_RV_LIVE = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y, universe=Universe.USD_BLOC_ALL, name="USDBLOC_SW_RV_LIVE"
    )
    EM_EXASIA_ALL_G2_RV_LIVE = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y, universe=Universe.EM_EXASIA_ALL_G2_RV_LIVE, name="EM_EXASIA_ALL_G2_RV_LIVE"
    )
    EM_EXASIA_G2_RV_LIVE = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y, universe=Universe.EM_EXASIA_G2_RV_LIVE, name="EM_EXASIA_G2_RV_LIVE"
    )
    EM_EXASIA_ALL_RV_LIVE = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y, universe=Universe.EM_EXASIA_ALL_RV_LIVE, name="EM_EXASIA_ALL_RV_LIVE"
    )
    EM_GLOBAL_G2_RV_LIVE = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y, universe=Universe.EM_GLOBAL_G2_RV_LIVE, name="EM_GLOBAL_G2_RV_LIVE"
    )
    EM_GLOBAL_ONLY_RV_LIVE = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y, universe=Universe.EM_GLOBAL_ONLY_RV_LIVE, name="EM_GLOBAL_ONLY_RV_LIVE"
    )
    GLOBAL_SW_2Y_LIVE = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_2Y, universe=Universe.GLOBAL_LIVE, name="GLOBAL_SW_2Y_LIVE"
    )
    # live plus denotes global live + BRL and COP
    GLOBAL_SW_2Y_LIVE_PLUS = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_2Y, universe=Universe.GLOBAL_LIVE_PLUS, name="GLOBAL_SW_2Y_LIVE_PLUS"
    )
    GLOBAL_SW_FE_TRADED = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_2Y, universe=Universe.GLOBAL_FE_TRADED, name="GLOBAL_SW_FE_TRADED"
    )
    GLOBAL_SW_1Y1Y_LIVE_PLUS = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_1Y1Y, universe=Universe.GLOBAL_LIVE_PLUS, name="GLOBAL_SW_1Y1Y_LIVE_PLUS"
    )
    RISK_MODEL_SW_5Y = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y, universe=Universe.RISK_MODEL, name="RISK_MODEL_SW_5Y"
    )
    RISK_MODEL_SW_EURMC_5Y = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y_EURMC, universe=Universe.RISK_MODEL, name="RISK_MODEL_SW_EURMC_5Y"
    )
    RISK_MODEL_SW_10Y = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_10Y, universe=Universe.RISK_MODEL, name="RISK_MODEL_SW_10Y"
    )
    RISK_MODEL_SW_2Y = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_2Y, universe=Universe.RISK_MODEL, name="RISK_MODEL_SW_2Y"
    )
    RISK_MODEL_SW_1Y1Y = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_1Y1Y, universe=Universe.RISK_MODEL, name="RISK_MODEL_SW_1Y1Y"
    )
    G5_SW_5Y = BaseAssetSpec.from_parent(AssetConfigGlobal.GLOBAL_SW_5Y, universe=Universe.G5, name="G5_SW_5Y")
    G3_SW_5Y = BaseAssetSpec.from_parent(AssetConfigGlobal.GLOBAL_SW_5Y, universe=Universe.G3, name="G3_SW_5Y")
    G5_EXGBP_SW_5Y = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y, universe=Universe.G5_EXGBP, name="G5_EXGBP_SW_5Y"
    )
    EURUSD_SW_5Y = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y, universe=Universe.EUR_USD, name="EURUSD_SW_5Y"
    )
    US_SW_5Y = BaseAssetSpec.from_parent(AssetConfigGlobal.GLOBAL_SW_5Y, universe=Universe.US, name="US_SW_5Y")
    EM_LIQ_SW_5Y = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y, universe=Universe.EM_LIQ, name="EM_LIQ_SW_5Y"
    )
    CEEMEA_SW_5Y_LIVE = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y, universe=Universe.CEEMEA_LIVE, name="CEEMEA_SW_5Y_LIVE"
    )
    CEEMEA_SW_5Y_LIVE_EXGBP_WCHF = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y, universe=Universe.CEEMEA_LIVE_EXGBP_WCHF, name="CEEMEA_SW_5Y_LIVE_EXGBP_WCHF"
    )
    CEEMEA_SW_5Y_LIVE_EXGBP_WCHF_EURMC = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y_EURMC,
        universe=Universe.CEEMEA_LIVE_EXGBP_WCHF,
        name="CEEMEA_SW_5Y_LIVE_EXGBP_WCHF_EURMC",
    )
    CEEMEA_SW_5Y_LIVE_ALL = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y, universe=Universe.CEEMEA_LIVE_ALL, name="CEEMEA_SW_5Y_LIVE_ALL"
    )
    CEEMEA_EXGBP_SW_5Y_LIVE = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y, universe=Universe.CEEMEA_EXGBP_LIVE, name="CEEMEA_EXGBP_SW_5Y_LIVE"
    )
    APAC_SW_5Y_LIVE = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y, universe=Universe.APAC_LIVE, name="APAC_SW_5Y_LIVE"
    )
    APAC_SW_5Y_LIVE_ASMC = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y_ASMC, universe=Universe.APAC_LIVE, name="APAC_SW_5Y_LIVE_ASMC"
    )
    APAC_SW_5Y_LIVE_AUMC = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y_AUMC, universe=Universe.APAC_LIVE, name="APAC_SW_5Y_LIVE_AUMC"
    )
    GLOBAL_5Y5Y_LIVE = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y5Y, universe=Universe.GLOBAL_LIVE, name="GLOBAL_5Y5Y_LIVE"
    )
    CE3_5Y5Y = BaseAssetSpec.from_parent(AssetConfigGlobal.GLOBAL_SW_5Y5Y, universe=Universe.CE3, name="CE3_5Y5Y")
    ZAR_MXN_CLP_5Y5Y = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y5Y, universe=Universe.ZAR_MXN_CLP, name="ZAR_MXN_CLP_5Y5Y"
    )
    G7_5Y5Y = BaseAssetSpec.from_parent(AssetConfigGlobal.GLOBAL_SW_5Y5Y, universe=Universe.G7, name="G7_5Y5Y")
    EURO_BLOC_5Y5Y = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y5Y, universe=Universe.EURO_BLOC, name="EURO_BLOC_5Y5Y"
    )
    USD_ASIA_5Y5Y = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y5Y, universe=Universe.USD_ASIA, name="USD_ASIA_5Y5Y"
    )
    USD_BLOC_G10_5Y5Y = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y5Y, universe=Universe.USD_BLOC_G10, name="USD_BLOC_G10_5Y5Y"
    )
    EXASIA_ALL_SW_5Y_LIVE_WCHF = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y, universe=Universe.EXASIA_LIVE_ALL_WCHF, name="EXASIA_ALL_SW_5Y_LIVE_WCHF"
    )
    EXASIA_ALL_SW_5Y5Y_LIVE_WCHF = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y5Y, universe=Universe.EXASIA_LIVE_ALL_WCHF, name="EXASIA_ALL_SW_5Y5Y_LIVE_WCHF"
    )
    SYS_XMKT_RV_5Y_EURMC = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y_EURMC, universe=Universe.EXASIA_LIVE_ALL_WCHF, name="SYS_XMKT_RV_5Y_EURMC"
    )
    # slopes
    GLOBAL_SW_RN_5x10 = AssetConfigGlobal.GLOBAL_SW_RN_5x10
    RISK_MODEL_SW_RN_5x10 = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_RN_5x10, universe=Universe.RISK_MODEL, name="RISK_MODEL_SW_RN_5x10"
    )

    GLOBAL_SW_RN_2x5 = AssetConfigGlobal.GLOBAL_SW_RN_2x5
    GLOBAL_SW_RN_2x5_TRADED = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_RN_2x5, universe=Universe.GLOBAL_SLP_2X5_TRADED, name="GLOBAL_SW_RN_2x5_TRADED"
    )
    RISK_MODEL_SW_RN_2x5 = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_RN_2x5, universe=Universe.RISK_MODEL, name="RISK_MODEL_SW_RN_2x5"
    )
    GLOBAL_5Y_SW_RN_2x5 = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_RN_2x5, universe=Universe.GLOBAL_2Yx5Y, name="GLOBAL_5Y_SW_RN_2x5"
    )
    EM_SW_RN_2x5 = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_RN_2x10, universe=Universe.EM, name="EM_SW_RN_2x5"
    )

    GLOBAL_10Y_SW_RN_5x10 = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_RN_5x10, universe=Universe.GLOBAL_5Yx10Y, name="GLOBAL_10Y_SW_RN_5x10"
    )
    GLOBAL_10Y_SW_RN_5x10_CE3 = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_RN_5x10, universe=Universe.CE3, name="GLOBAL_10Y_SW_RN_5x10_CE3"
    )
    GLOBAL_10Y_SW_RN_5x10_APAC = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_RN_5x10, universe=Universe.USD_ASIA, name="GLOBAL_10Y_SW_RN_5x10_APAC"
    )
    GLOBAL_10Y_SW_RN_5x10_OG = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_RN_5x10, universe=Universe.GLOBAL_5Yx10Y_OG, name="GLOBAL_10Y_SW_RN_5x10_OG"
    )
    G6_SW_RN_5x10 = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_RN_5x10, universe=Universe.G6, name="G6_SW_RN_5x10"
    )
    GLOBAL_SW_3Y2Yx5Y5Y = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_3Y2Yx5Y5Y, universe=Universe.GLOBAL_10Y, name="GLOBAL_SW_3Y2Yx5Y5Y"
    )
    GLOBAL_SW_2Y1Yx4Y1Y = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_2Y1Yx4Y1Y, universe=Universe.GLOBAL_2Yx5Y, name="GLOBAL_SW_2Y1Yx4Y1Y"
    )

    GLOBAL_SW_1Y1Yx3Y1Y_LIVE = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_1Y1Yx3Y1Y, universe=Universe.GLOBAL_FWD_CRVS_LIVE, name="GLOBAL_SW_1Y1Yx3Y1Y_LIVE"
    )

    GLOBAL_SW_1Y2Yx3Y2Y_LIVE = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_1Y2Yx3Y2Y, universe=Universe.GLOBAL_FWD_CRVS_LIVE, name="GLOBAL_SW_1Y2Yx3Y2Y_LIVE"
    )

    GLOBAL_SW_2Y3Y_LIVE = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_2Y3Y, universe=Universe.GLOBAL_FWD_CRVS_LIVE, name="GLOBAL_SW_2Y3Y_LIVE"
    )

    GLOBAL_SW_5Y5Y_LIVE = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y5Y, universe=Universe.GLOBAL_FWD_CRVS_LIVE, name="GLOBAL_SW_5Y5Y_LIVE"
    )

    GLOBAL_SW_2Y1Yx4Y1Y_LIVE = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_2Y1Yx4Y1Y, universe=Universe.GLOBAL_FWD_CRVS_LIVE, name="GLOBAL_SW_2Y1Yx4Y1Y_LIVE"
    )
    GLOBAL_SW_3Y2Yx5Y2Y_LIVE = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_3Y2Yx5Y2Y, universe=Universe.GLOBAL_FWD_CRVS_LIVE, name="GLOBAL_SW_3Y2Yx5Y2Y_LIVE"
    )
    GLOBAL_SW_3Y2Yx5Y5Y_LIVE = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_3Y2Yx5Y5Y, universe=Universe.GLOBAL_FWD_CRVS_LIVE, name="GLOBAL_SW_3Y2Yx5Y5Y_LIVE"
    )
    GLOBAL_SW_5Y2Yx7Y3Y_LIVE = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5Y2Yx7Y3Y, universe=Universe.GLOBAL_FWD_CRVS_LIVE, name="GLOBAL_SW_5Y2Yx7Y3Y_LIVE"
    )
    GLOBAL_SW_4Y1Yx7Y3Y_LIVE = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_4Y1Yx7Y3Y, universe=Universe.GLOBAL_FWD_CRVS_LIVE, name="GLOBAL_SW_4Y1Yx7Y3Y_LIVE"
    )
    G6_EMLIQ_SW_2Y1Yx4Y1Y = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_2Y1Yx4Y1Y, universe=Universe.G6_EM_LIQ, name="G6_EMLIQ_SW_2Y1Yx4Y1Y"
    )
    G6_EMLIQ_SW_1Y1Yx2Y1Y = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_1Y1Yx2Y1Y, universe=Universe.G6_EM_LIQ, name="G6_EMLIQ_SW_1Y1Yx2Y1Y"
    )
    G6_EMLIQ_SW_3Y2Yx5Y5Y = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_3Y2Yx5Y2Y, universe=Universe.G6_EM_LIQ, name="G6_EMLIQ_SW_3Y2Yx5Y5Y"
    )
    G6_SW_3Y2Yx5Y5Y = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_3Y2Yx5Y2Y, universe=Universe.G6, name="G6_SW_3Y2Yx5Y5Y"
    )

    GLOBAL_SW_3Y2Yx5Y5Y_OG = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_3Y2Yx5Y2Y, universe=Universe.GLOBAL_5Yx10Y_OG, name="GLOBAL_SW_3Y2Yx5Y5Y_OG"
    )

    # flies
    GLOBAL_SW_2x5x10 = AssetConfigGlobal.GLOBAL_SW_2x5x10
    GLOBAL_SW_RN_2x5x10 = AssetConfigGlobal.GLOBAL_SW_RN_2x5x10
    RISK_MODEL_SW_RN_2x5x10 = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_RN_2x5x10, universe=Universe.RISK_MODEL, name="RISK_MODEL_SW_RN_2x5x10"
    )

    # FX
    GLOBAL_FX_DX_IMM = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_FX_DX_IMM, universe=Universe.GLOBAL_FX_DX_RISK, name="GLOBAL_FX_DX_IMM"
    )
    FX_USD_FACTOR = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_FX_DX_IMM, universe=Universe.FX_USD_FACTOR, name="FX_USD_FACTOR"
    )
    FX_EUR_FACTOR = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_FX_EURX_IMM, universe=Universe.FX_EUR_FACTOR, name="FX_EUR_FACTOR"
    )
    GLOBAL_FX_EURX_IMM = AssetConfigGlobal.GLOBAL_FX_EURX_IMM
    GLOBAL_FX_CP_IMM = AssetConfigGlobal.GLOBAL_FX_CP_IMM
    GLOBAL_FX_DX_IMM_LIVE = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_FX_DX_IMM, universe=Universe.GLOBAL_FX_DX_LIVE, name="GLOBAL_FX_DX_IMM_LIVE"
    )
    GLOBAL_FX_CP_IMM_LIVE = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_FX_CP_IMM, universe=Universe.GLOBAL_FX_CP_LIVE, name="GLOBAL_FX_CP_IMM_LIVE"
    )
    GLOBAL_FX_CP_TRADED = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_FX_CP_IMM, universe=Universe.GLOBAL_FX_CP_TRADED, name="GLOBAL_FX_CP_TRADED"
    )
    GLOBAL_FX_CP_DX_TRADED = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_FX_CP_IMM, universe=Universe.GLOBAL_FX_CP_DX_TRADED, name="GLOBAL_FX_CP_DX_TRADED"
    )
    GLOBAL_FX_CP_DX_TRADED_EX_INR = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_FX_CP_IMM,
        universe=Universe.GLOBAL_FX_CP_DX_TRADED_EX_INR,
        name="GLOBAL_FX_CP_DX_TRADED_EX_INR",
    )
    GLOBAL_FX_CP_DX_CB = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_FX_CP_IMM, universe=Universe.GLOBAL_FX_CP_CB, name="GLOBAL_FX_CP_DX_CB"
    )
    GLOBAL_FX_CP_EX_TRADED = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_FX_CP_IMM, universe=Universe.GLOBAL_FX_CP_EX_TRADED, name="GLOBAL_FX_CP_EX_TRADED"
    )

    # Collections
    GLOBAL_BUCKETED_FWD = AssetConfigGlobal.GLOBAL_BUCKETED_FWD
    GLOBAL_BUCKETED_FWD_NEW = AssetConfigGlobal.GLOBAL_BUCKETED_FWD_NEW
    GLOBAL_BUCKETED_FWD_TRADED = AssetConfigGlobal.GLOBAL_BUCKETED_FWD_TRADED

    GLOBAL_LIVE_SW_3Y2Y = SwapSpec(
        universe=Universe.GLOBAL_LIVE, tenors='3Y2Y', name="GLOBAL_LIVE_SW_3Y2Y", **DEFAULT_SW_SPECS
    )


@unique
@ut.check_dataclass_enum_name
class AssetConfigRsch(ut.EnumConfig):
    # outrights
    GLOBAL_SW_10Y = AssetConfigGlobal.GLOBAL_SW_10Y
    G5_SW_MULTI_TENOR = SwapSpec(
        universe="USD", tenors=["2Y", "5Y", "7Y"], pivot_func=SwapResolver.pivot_func, name="G5_SW_MULTI_TENOR"
    )

    # slopes
    GLOBAL_SW_2x5 = AssetConfigGlobal.GLOBAL_SW_2x5
    GLOBAL_SW_5x10 = BaseAssetSpec.from_parent(
        AssetConfigGlobal.GLOBAL_SW_5x10, universe=Universe.GLOBAL_5Yx10Y, name="GLOBAL_SW_5x10"
    )

    # flies
    GLOBAL_SW_2x5x10 = AssetConfigGlobal.GLOBAL_SW_2x5x10

    # collections
    COLLECTION1 = AssetCollectionSpec.from_str("COLLECTION1", ["SW_G5_5Y", "SW_G5_2Yx7Y", "FX_AUDUSD_IMM"])
    COLLECTION2 = AssetCollectionSpec.from_enums(
        "COLLECTION2", [AssetConfigProd.GLOBAL_FX_CP_IMM, AssetConfigProd.G5_SW_5Y]
    )
