import pymap.util as ut
import pymap.secmaster as sm
from pymap.assets.asset_enums import UniverseItem


@ut.check_dataclass_enum_name
class Universe(ut.EnumConfig):
    GLOBAL = UniverseItem(
        "GLOBAL",
        [
            'AUD',
            'BRL',
            'CAD',
            'CHF',
            'CLP',
            'CNY',
            'COP',
            'CZK',
            'EUR',
            'GBP',
            'HKD',
            'HUF',
            'ILS',
            'INR',
            'JPY',
            'KRW',
            'MXN',
            'MYR',
            'NOK',
            'NZD',
            'PLN',
            'SEK',
            'SGD',
            'THB',
            'TWD',
            'USD',
            'ZAR',
        ],
    )
    RISK_MODEL = UniverseItem("RISK_MODEL", GLOBAL.universe_members)
    GLOBAL_XMKT_LIVE = UniverseItem(
        "GLOBAL_XMKT_LIVE",
        [
            'AUD',
            'CAD',
            'CHF',
            'CLP',
            'CNY',
            'CZK',
            'EUR',
            'GBP',
            'HUF',
            'ILS',
            'INR',
            'KRW',
            'MXN',
            'NOK',
            'NZD',
            'PLN',
            'SEK',
            'THB',
            'USD',
            'ZAR',
        ],
    )
    GLOBAL_XMKT_LIVE_PLUS = UniverseItem(
        "GLOBAL_XMKT_LIVE_PLUS",
        [
            'AUD',
            'BRL',
            'CAD',
            'CHF',
            'CLP',
            'CNY',
            'COP',
            'CZK',
            'EUR',
            'GBP',
            'HUF',
            'ILS',
            'INR',
            'KRW',
            'MXN',
            'NOK',
            'NZD',
            'PLN',
            'SEK',
            'THB',
            'USD',
            'ZAR',
        ],
    )
    GLOBAL_RV_LIVE = UniverseItem(
        "GLOBAL_RV_LIVE",
        [
            'AUD',
            'CAD',
            'CHF',
            'CLP',
            'COP',
            'CZK',
            'EUR',
            'GBP',
            'HUF',
            'ILS',
            'MXN',
            'NOK',
            'PLN',
            'SEK',
            'USD',
            'ZAR',
        ],
    )
    GLOBAL_LIVE = UniverseItem(
        "GLOBAL_LIVE",
        [
            'AUD',
            'CAD',
            'CHF',
            'CLP',
            'CNY',
            'CZK',
            'EUR',
            'GBP',
            'HKD',
            'HUF',
            'ILS',
            'INR',
            'KRW',
            'MXN',
            'NOK',
            'NZD',
            'PLN',
            'SEK',
            'SGD',
            'THB',
            'USD',
            'ZAR',
        ],
    )
    GLOBAL_SLP_2X5_TRADED = UniverseItem(
        "GLOBAL_SLP_2X5_TRADED",
        [
            'AUD',
            'CAD',
            'CHF',
            'CLP',
            'CNY',
            'CZK',
            'EUR',
            'GBP',
            'HUF',
            'ILS',
            'INR',
            'KRW',
            'MXN',
            'NOK',
            'NZD',
            'PLN',
            'SEK',
            'THB',
            'USD',
            'ZAR',
        ],
    )

    GLOBAL_LIVE_PLUS = UniverseItem(
        "GLOBAL_LIVE_PLUS",
        [
            'AUD',
            'BRL',
            'CAD',
            'CHF',
            'CLP',
            'CNY',
            'COP',
            'CZK',
            'EUR',
            'GBP',
            'HKD',
            'HUF',
            'ILS',
            'INR',
            'KRW',
            'MXN',
            'NOK',
            'NZD',
            'PLN',
            'SEK',
            'SGD',
            'THB',
            'USD',
            'ZAR',
        ],
    )
    GLOBAL_FE_TRADED = UniverseItem(
        "GLOBAL_FE_TRADED",
        [
            'AUD',
            'BRL',
            'CAD',
            'CHF',
            'CLP',
            'CNY',
            'COP',
            'CZK',
            'EUR',
            'GBP',
            'HUF',
            'ILS',
            'INR',
            'KRW',
            'MXN',
            'NOK',
            'NZD',
            'PLN',
            'SEK',
            'THB',
            'USD',
            'ZAR',
        ],
    )
    GLOBAL_10Y = UniverseItem(
        "GLOBAL_10Y",
        [
            'AUD',
            'CAD',
            'CHF',
            'CZK',
            'EUR',
            'GBP',
            'HKD',
            'HUF',
            'ILS',
            'JPY',
            'KRW',
            'MXN',
            'NZD',
            'PLN',
            'SEK',
            'SGD',
            'THB',
            'USD',
            'ZAR',
        ],
    )
    GLOBAL_2Yx5Y = UniverseItem(
        "GLOBAL_2Yx5Y",
        [
            'AUD',
            'CAD',
            'CHF',
            'CLP',
            'CNY',
            'CZK',
            'EUR',
            'GBP',
            'HKD',
            'HUF',
            'ILS',
            'INR',
            'KRW',
            'MXN',
            'NOK',
            'NZD',
            'PLN',
            'SEK',
            'SGD',
            'THB',
            'USD',
            'ZAR',
        ],
    )
    GLOBAL_5Yx10Y_OG = UniverseItem(
        "GLOBAL_5Yx10Y_OG",
        [
            'AUD',
            'CAD',
            'CHF',
            'CZK',
            'EUR',
            'GBP',
            'HKD',
            'HUF',
            'ILS',
            'KRW',
            'MXN',
            'NOK',
            'NZD',
            'PLN',
            'SEK',
            'SGD',
            'THB',
            'USD',
            'ZAR',
        ],
    )
    GLOBAL_5Yx10Y = UniverseItem(
        "GLOBAL_5Yx10Y",
        [
            'AUD',
            'CAD',
            'CHF',
            'EUR',
            'GBP',
            'ILS',
            'KRW',
            'MXN',
            'NZD',
            'SEK',
            'USD',
            'ZAR',
        ],
    )
    GLOBAL_FWD_CRVS_LIVE = UniverseItem(
        "GLOBAL_FWD_CRVS_LIVE",
        [
            'AUD',
            'CAD',
            'CHF',
            'CZK',
            'EUR',
            'GBP',
            'HKD',
            'ILS',
            'KRW',
            'MXN',
            'NZD',
            'PLN',
            'SEK',
            'SGD',
            'USD',
            'ZAR',
        ],
    )
    USD_BLOC_ALL = UniverseItem("USD_BLOC_ALL", ['AUD', 'CAD', 'HKD', 'KRW', 'SGD', 'USD'])
    USD_BLOC_G10 = UniverseItem("USD_BLOC_G10", ['AUD', 'CAD', 'NZD', 'USD'])
    EM_ASIA = UniverseItem("EM_ASIA", ['CNY', 'HKD', 'INR', 'KRW', 'MYR', 'SGD', 'THB', 'TWD'])
    EM_EXASIA_ALL_G2_RV_LIVE = UniverseItem(
        "EM_EXASIA_ALL_G2_RV_LIVE",
        [
            'CLP',
            'COP',
            'CZK',
            'HUF',
            'ILS',
            'MXN',
            'PLN',
            'USD',
            'ZAR',
        ],
    )
    EM_EXASIA_G2_RV_LIVE = UniverseItem(
        "EM_EXASIA_G2_RV_LIVE",
        [
            'CZK',
            'HUF',
            'ILS',
            'MXN',
            'PLN',
            'USD',
            'ZAR',
        ],
    )
    EM_EXASIA_ALL_RV_LIVE = UniverseItem(
        "EM_EXASIA_ALL_RV_LIVE",
        [
            'CLP',
            'COP',
            'CZK',
            'HUF',
            'ILS',
            'MXN',
            'PLN',
            'ZAR',
        ],
    )
    EXASIA_LIVE_ALL_WCHF = UniverseItem(
        "EXASIA_LIVE_ALL_WCHF",
        [
            'CHF',
            'EUR',
            'CZK',
            'ILS',
            'PLN',
            'SEK',
            'NOK',
            'HUF',
            'MXN',
            'USD',
            'ZAR',
            'GBP',
            'CAD',
            "AUD",
            "KRW",
            "NZD",
        ],
    )
    EM_GLOBAL_G2_RV_LIVE = UniverseItem(
        "EM_GLOBAL_G2_RV_LIVE",
        [
            'CLP',
            'COP',
            'CZK',
            'HUF',
            'ILS',
            'INR',
            'KRW',
            'MXN',
            'PLN',
            'THB',
            'USD',
            'ZAR',
        ],
    )
    EM_GLOBAL_ONLY_RV_LIVE = UniverseItem(
        "EM_GLOBAL_ONLY_RV_LIVE",
        [
            'CLP',
            'COP',
            'CZK',
            'HUF',
            'ILS',
            'INR',
            'KRW',
            'MXN',
            'PLN',
            'THB',
            'ZAR',
        ],
    )
    USD_ASIA = UniverseItem("USD_ASIA", ['HKD', 'KRW', 'SGD', 'THB', 'USD'])
    LIQ_ASIA = UniverseItem("LIQ_ASIA", ['AUD', 'HKD', 'KRW', 'SGD', 'USD'])
    USD_BLOC_ASIA = UniverseItem("USD_BLOC_ASIA", ['AUD', 'HKD', 'KRW', 'NZD', 'SGD', 'THB', 'USD'])
    EMEA = UniverseItem("EMEA", ['CHF', 'CZK', 'EUR', 'GBP', 'HUF', 'ILS', 'NOK', 'PLN', 'SEK', 'ZAR'])
    EURO_BLOC = UniverseItem("EURO_BLOC", ['CHF', 'EUR', 'SEK'])
    CE3 = UniverseItem("CE3", ['CZK', 'HUF', 'PLN'])
    CE_PLUS = UniverseItem("CE_PLUS", CE3.universe_members + ['ILS'])
    EUROPE = UniverseItem("EUROPE", EURO_BLOC.universe_members + CE3.universe_members)
    LATAM = UniverseItem("LATAM", ['CLP', 'COP', 'MXN', 'BRL'])
    LATAM_PLUS = UniverseItem("LATAM_PLUS", LATAM.universe_members + ['ZAR'])
    ZAR_MXN_CLP = UniverseItem("ZAR_MXN_CLP", ['CLP', 'MXN', 'ZAR'])
    EM = UniverseItem("EM", EM_ASIA.universe_members + CE_PLUS.universe_members + LATAM_PLUS.universe_members)
    G5 = UniverseItem("G5", ['AUD', 'CAD', 'EUR', 'GBP', 'USD'])
    G3 = UniverseItem("G3", ['EUR', 'GBP', 'USD'])
    G5_EXGBP = UniverseItem("G5_EXGBP", ['AUD', 'CAD', 'EUR', 'USD'])
    G10 = UniverseItem("G10", ['AUD', 'CAD', 'CHF', 'EUR', 'GBP', 'JPY', 'NOK', 'NZD', 'SEK', 'USD'])
    G7 = UniverseItem("G7", ['AUD', 'CAD', 'CHF', 'EUR', 'GBP', 'SEK', 'USD'])
    G6 = UniverseItem("G6", ['AUD', 'CAD', 'EUR', 'GBP', 'SEK', 'USD'])
    EM_LIQ = UniverseItem("EM_LIQ", ['INR', 'KRW', 'CZK', 'PLN', 'ZAR', 'MXN'])
    EM_TIER1 = UniverseItem("EM_TIER1", ['KRW', 'ZAR', 'MXN'])
    EM_TIER2 = UniverseItem("EM_TIER2", ['HKD', 'SGD', 'CZK', 'PLN'])
    G6_EM_LIQ = UniverseItem("G6_EM_LIQ", G6.universe_members + EM_TIER1.universe_members + EM_TIER2.universe_members)
    EUR_USD = UniverseItem("EUR_USD", ['EUR', 'USD'])
    EUR_GBP = UniverseItem("EUR_USD", ['EUR', 'GBP'])
    GBP_USD = UniverseItem("EUR_USD", ['GBP', 'USD'])
    US = UniverseItem("US", ['USD'])
    MXN_ZAR = UniverseItem("MXN_ZAR", ['MXN', 'ZAR'])
    SGD_USD = UniverseItem("SGD_USD", ['SGD', 'USD'])
    HKD_USD = UniverseItem("HKD_USD", ['HKD', 'USD'])
    AUD_NZD = UniverseItem("AUD_NZD", ['AUD', 'NZD'])
    CAD_USD = UniverseItem("CAD_USD", ['CAD', 'USD'])
    GLOBAL_FX_DX = UniverseItem(
        "GLOBAL_FX_DX",
        [
            'USDCLP',
            'USDCOP',
            'USDTHB',
            'USDTWD',
            'USDINR',
            'USDIDR',
            'USDPHP',
            'USDSEK',
            'USDNOK',
            'USDGBP',
            'USDMXN',
            'USDKRW',
            'USDCAD',
            'USDBRL',
            'USDTRY',
            'USDILS',
            'USDZAR',
            'USDJPY',
            'USDNZD',
            'USDEUR',
            'USDAUD',
            'USDCNH',
            'USDCNY',
            'USDCZK',
            'USDHUF',
            'USDPLN',
            'USDCHF',
            'USDPEN',
            'USDSGD',
            'USDHKD',
            'USDMYR',
            'USDXAU',
        ],
    )
    GLOBAL_FX_DX_RISK = UniverseItem(
        "GLOBAL_FX_DX_RISK",
        [
            'USDCLP',
            'USDCOP',
            'USDTHB',
            'USDTWD',
            'USDINR',
            'USDIDR',
            'USDPHP',
            'USDSEK',
            'USDNOK',
            'USDGBP',
            'USDMXN',
            'USDKRW',
            'USDCAD',
            'USDBRL',
            'USDTRY',
            'USDILS',
            'USDZAR',
            'USDJPY',
            'USDNZD',
            'USDEUR',
            'USDAUD',
            'USDCNH',
            'USDCNY',
            'USDCZK',
            'USDHUF',
            'USDPLN',
            'USDCHF',
            'USDPEN',
            'USDHKD',
            'USDSGD',
            'USDXAU',
        ],
    )

    GLOBAL_FX_EURX_RISK = UniverseItem(
        "GLOBAL_FX_EURX_RISK",
        [
            'EURINR',
            'EURSEK',
            'EURNOK',
            'EURGBP',
            'EURMXN',
            'EURKRW',
            'EURCAD',
            'EURBRL',
            'EURTRY',
            'EURILS',
            'EURZAR',
            'EURJPY',
            'EURNZD',
            'EURUSD',
            'EURAUD',
            'EURCNH',
            'EURCNY',
            'EURCZK',
            'EURHUF',
            'EURPLN',
            'EURCHF',
        ],
    )

    FX_USD_FACTOR = UniverseItem(
        "FX_USD_FACTOR",
        [
            'USDCLP',
            'USDCOP',
            'USDTHB',
            'USDTWD',
            'USDINR',
            'USDIDR',
            'USDPHP',
            'USDSEK',
            'USDNOK',
            'USDGBP',
            'USDMXN',
            'USDKRW',
            'USDCAD',
            'USDBRL',
            'USDTRY',
            'USDILS',
            'USDZAR',
            'USDJPY',
            'USDNZD',
            'USDEUR',
            'USDAUD',
            'USDCNH',
            'USDCZK',
            'USDHUF',
            'USDPLN',
            'USDCHF',
        ],
    )
    FX_EUR_FACTOR = UniverseItem(
        "FX_EUR_FACTOR",
        [
            'EURSEK',
            'EURNOK',
            'EURCAD',
            'EURTRY',
            'EURILS',
            'EURZAR',
            'EURJPY',
            'EURNZD',
            'EURUSD',
            'EURAUD',
            'EURCZK',
            'EURHUF',
            'EURPLN',
            'EURCHF',
            'EURGBP',
        ],
    )
    GLOBAL_FX_EURX = UniverseItem(
        "GLOBAL_FX_EURX",
        [
            'EURINR',
            'EURSEK',
            'EURNOK',
            'EURGBP',
            'EURMXN',
            'EURKRW',
            'EURCAD',
            'EURBRL',
            'EURTRY',
            'EURILS',
            'EURZAR',
            'EURJPY',
            'EURNZD',
            'EURUSD',
            'EURAUD',
            'EURCNH',
            'EURCZK',
            'EURHUF',
            'EURPLN',
            'EURCHF',
        ],
    )
    GLOBAL_FX_CP = UniverseItem("GLOBAL_FX_CP", sm.FXConventionProvider.get_tradeable_fx_pairs())
    GLOBAL_FX_CP_LIVE = UniverseItem(
        "GLOBAL_FX_CP_LIVE",
        [
            # EUR x Neighbors
            'EURCHF',
            'EURGBP',
            'EURNOK',
            'EURSEK',
            # EUR x CE3
            'EURCZK',
            'EURPLN',
            'EURHUF',
            # Majors ex JPY
            'EURUSD',
            'GBPUSD',
            'NZDUSD',
            'AUDUSD',
            'USDCAD',
            # EM
            'USDILS',
            'USDTHB',
            'USDKRW',
            'USDINR',
            'USDPHP',
            'USDCLP',
            'USDBRL',
            # High vol
            'USDZAR',
            'USDMXN',
            'USDCOP',
        ],
    )
    GLOBAL_FX_CP_TRADED = UniverseItem(
        "GLOBAL_FX_CP_TRADED",
        [
            # EUR x Neighbors
            'EURCHF',
            'EURGBP',
            'EURNOK',
            'EURSEK',
            # EUR x CE3
            'EURCZK',
            'EURPLN',
            'EURHUF',
            # Majors ex USDJPY, EURUSD
            'GBPUSD',
            'NZDUSD',
            'AUDUSD',
            'USDCAD',
            # EM
            'USDILS',
            'USDTHB',
            'USDKRW',
            'USDINR',
            'USDCLP',
            # High vol
            'USDZAR',
            'USDMXN',
            'USDCOP',
        ],
    )
    GLOBAL_FX_CP_DX_TRADED = UniverseItem(
        "GLOBAL_FX_CP_DX_TRADED",
        [
            # Majors ex USDJPY, EURUSD
            'GBPUSD',
            'EURUSD',
            'NZDUSD',
            'AUDUSD',
            'USDCAD',
            'USDSEK',
            'USDNOK',
            # EM
            # 'USDILS',
            'USDTHB',
            'USDKRW',
            'USDINR',
            'USDCLP',
            'USDHUF',
            'USDCZK',
            'USDPLN',
            'USDPHP',
            'USDIDR',
            # High vol
            'USDZAR',
            'USDMXN',
            'USDCOP',
            'USDBRL',
        ],
    )

    GLOBAL_FX_CP_DX_TRADED_EX_INR = UniverseItem(
        "GLOBAL_FX_CP_DX_TRADED_EX_INR",
        [
            # Majors ex USDJPY, EURUSD
            'GBPUSD',
            'EURUSD',
            'NZDUSD',
            'AUDUSD',
            'USDCAD',
            'USDSEK',
            'USDNOK',
            # EM
            'USDILS',
            'USDTHB',
            'USDKRW',
            'USDCLP',
            'USDHUF',
            'USDCZK',
            'USDPLN',
            'USDPHP',
            'USDIDR',
            # High vol
            'USDZAR',
            'USDMXN',
            'USDCOP',
            'USDBRL',
        ],
    )

    GLOBAL_FX_CP_CB = UniverseItem(
        "GLOBAL_FX_CP_CB",
        [
            # Majors ex USDJPY, EURUSD
            'GBPUSD',
            'EURUSD',
            'NZDUSD',
            'AUDUSD',
            'USDCAD',
            'USDSEK',
            'USDNOK',
            # EM
            'USDILS',
            'USDTHB',
            'USDKRW',
            'USDHUF',
            'USDCZK',
            'USDPLN',
            # High vol
            'USDZAR',
            'USDMXN',
            'USDBRL',
        ],
    )

    GLOBAL_FX_CP_EX_TRADED = UniverseItem(
        "GLOBAL_FX_CP_EX_TRADED",
        [
            # EUR x Neighbors
            'EURCHF',
            'EURGBP',
            'EURNOK',
            'EURSEK',
            # EUR x CE3
            'EURCZK',
            'EURPLN',
            'EURHUF',
        ],
    )
    GLOBAL_FX_DX_LIVE = UniverseItem(
        "GLOBAL_FX_DX_LIVE",
        [
            # Majors
            'USDEUR',
            'USDGBP',
            'USDAUD',
            'USDNZD',
            'USDCAD',
            # EUR area
            'USDSEK',
            'USDNOK',
            'USDCHF',
            # CE3
            'USDPLN',
            'USDCZK',
            'USDHUF',
            # EM
            'USDILS',
            'USDTHB',
            'USDCLP',
            'USDKRW',
            'USDPHP',
            'USDINR',
            'USDPEN',
            'USDIDR',
            # High vol
            'USDCOP',
            'USDMXN',
            'USDZAR',
        ],
    )
    CEEMEA_LIVE = UniverseItem(
        "CEEMEA_LIVE",
        [
            'USD',
            'CHF',
            'EUR',
            'CZK',
            'ILS',
            'PLN',
            'SEK',
            'NOK',
        ],
    )
    CEEMEA_LIVE_EXGBP_WCHF = UniverseItem(
        "CEEMEA_LIVE_EXGBP_WCHF",
        [
            'CHF',
            'EUR',
            'CZK',
            'ILS',
            'PLN',
            'SEK',
            'NOK',
        ],
    )
    CEEMEA_LIVE_ALL = UniverseItem(
        "CEEMEA_LIVE_ALL",
        [
            'USD',
            'CHF',
            'EUR',
            'GBP',
            'CZK',
            'ILS',
            'PLN',
            'SEK',
            'NOK',
        ],
    )
    CEEMEA_EXGBP_LIVE = UniverseItem(
        "CEEMEA_EXGBP_LIVE",
        [
            'EUR',
            'CZK',
            'ILS',
            'PLN',
            'SEK',
            'NOK',
        ],
    )
    APAC_LIVE = UniverseItem(
        "APAC_LIVE",
        [
            'USD',
            'HKD',
            'KRW',
            'INR',
            'SGD',
            'THB',
            'NZD',
            'AUD',
        ],
    )
    GLOBAL_FX_SINGLE_LEG = UniverseItem(
        "GLOBAL_FX_SINGLE_LEG",
        [
            'AUD',
            'BRL',
            'CAD',
            'CHF',
            'CLP',
            'CNY',
            'CZK',
            'EUR',
            'GBP',
            'HKD',
            'HUF',
            'ILS',
            'INR',
            'KRW',
            'MXN',
            'NOK',
            'NZD',
            'PLN',
            'SEK',
            'SGD',
            'THB',
            'USD',
            'ZAR',
            'IDR',
            'PHP',
            'PEN',
            'COP',
        ],
    )
