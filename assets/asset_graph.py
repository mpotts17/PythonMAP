from dataclasses import dataclass

import pymap.data_structures as ds
import pymap.extern as ex
import pymap.util as ut
from pymap.assets.base import BaseAsset


class AssetKey(ds.BaseGraphKey):
    def __init__(self, name: str) -> None:
        self.name = name

    def __eq__(self, other: object) -> bool:
        if isinstance(other, AssetKey):
            return self.name == other.name
        else:
            return False

    def __repr__(self) -> str:
        return f'{__class__.__name__}({self.name})'

    def __hash__(self) -> int:
        return self.name.__hash__()


class AssetKeyFactory:
    STRAT_ASSETS = AssetKey("STRAT_ASSET")
    STRAT_EXP_ASSETS = AssetKey("STRAT_EXP_ASSET")


@dataclass(frozen=True)
class AssetEvalArgs(ds.BaseEvalArgs):
    build_type: ut.BuildType = ut.BuildType.DB_USER_PREF

    def to_cs_args(self):
        start_dt, end_dt = ex.to_cs_date_range(self.start_dt, self.end_dt)
        # TODO change this when the c# supports build
        act_bt = ut.BuildType.DB_USER_PREF if self.build_type == ut.BuildType.BUILD else self.build_type
        return ex.AssetEvalArgsFactory.Create(
            build_type=ex.to_cs_build_type(act_bt),
            start_dt=start_dt,
            end_dt=end_dt,
            env=ex.to_cs_env(self.env),
        )


class AssetNode(ds.BaseNode):
    def __init__(self, key: AssetKey, asset: BaseAsset) -> None:
        super().__init__(key)
        assert isinstance(asset, BaseAsset)
        self.assets = asset
        self.asset_key = key
        self._facade: ex.StrategyFacade | None = None

    def __repr__(self) -> str:
        return f"{__class__.__name__}({self.key.__repr__()})"

    def set_strategy_facade(self, facade: ex.StrategyFacade) -> None:
        self._facade = facade

    def get_parent_nodes(self) -> list[ds.BaseNode]:
        return []

    # noinspection DuplicatedCode
    async def calculate_node(self, parents: list[ds.BaseNode] | None, *args, **kwargs) -> None:
        ds.BaseNode.check_eval_args(AssetEvalArgs, *args, **kwargs)
        eval_args: AssetEvalArgs = args[0]
        build_type = eval_args.build_type

        if build_type == ut.BuildType.NO_BUILD:
            return
        elif build_type == ut.BuildType.BUILD:
            await self.assets.build(start_dt=eval_args.start_dt, end_dt=eval_args.end_dt)
        elif build_type in ut.NONCOMPUTED_BUILD_TYPES:
            pre_bt = ut.DBUserPrefs.resolve_preference(build_type)
            act_bt = ut.BuildType.DB if pre_bt == ut.BuildType.SERVICE else pre_bt
            await self.assets.from_db(
                build_type=act_bt, start_dt=eval_args.start_dt, end_dt=eval_args.end_dt, env=eval_args.env
            )
        else:
            raise ValueError(f"Invalid build type: {build_type}")

        cs_asset = await self.assets.to_cs_asset()
        self._facade.inject_asset_facade(self.asset_key.name, cs_asset)


class MktDataKey(ds.BaseGraphKey):
    def __init__(self, name: str) -> None:
        self.name = name

    def __eq__(self, other: object) -> bool:
        if isinstance(other, MktDataKey):
            return self.name == other.name
        else:
            return False

    def __repr__(self) -> str:
        return f'{__class__.__name__}({self.name})'

    def __hash__(self) -> int:
        return self.name.__hash__()


class MktDataKeyFactory:
    MKT_DATA = MktDataKey("MKT_DATA")


class MktDataNode(ds.BaseNode):
    def __init__(self, key: MktDataKey) -> None:
        super().__init__(key)

    def __repr__(self) -> str:
        return f"{__class__.__name__}({self.key.__repr__()})"

    def get_parent_nodes(self) -> list[ds.BaseNode]:
        return []

    # noinspection DuplicatedCode
    async def calculate_node(self, parents: list[ds.BaseNode] | None, *args, **kwargs) -> None:
        return
