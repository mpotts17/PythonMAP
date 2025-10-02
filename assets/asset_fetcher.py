import dataclasses
from enum import Enum
from typing import Union

from pymap.assets.base import BaseAsset
from pymap.assets.basket import Slope, Fly
from pymap.assets.swaps import Swap
from pymap.assets.fx import FX, RollDateGenerator
from pymap.assets.asset_collection import AssetCollection, SwapBucketCollection
from pymap.assets.asset_specs import SwapSpec, SlopeSpec, FlySpec, FXSpec, AssetCollectionSpec, SwapCollectionSpec


def get_asset(config: Union[Enum, dataclasses.dataclass]) -> BaseAsset:
    if isinstance(config, Enum):
        spec = config.value
        if isinstance(spec, Enum):
            return get_asset(spec)
        assert dataclasses.is_dataclass(
            spec
        ), f"{spec} of type {type(spec)} is not a dataclass extracted from {config} of type {type(config)}"
        spec = dataclasses.replace(spec, name=config.name)
    elif isinstance(config, (SwapSpec, SlopeSpec, FlySpec, FXSpec, AssetCollectionSpec, SwapCollectionSpec)):
        spec = config
    else:
        raise ValueError(f"Invalid asset {config}")

    if type(spec) == SwapSpec:  # noqa: E721
        asset = Swap(**spec.__dict__)
    elif type(spec) == SlopeSpec:  # noqa: E721
        asset = Slope(**spec.__dict__)
    elif type(spec) == FlySpec:  # noqa: E721
        asset = Fly(**spec.__dict__)
    elif type(spec) == FXSpec:  # noqa: E721
        # TODO(dsule): move this inside FX constructor so it can take roll rule instead of generator
        roll_date_generator = RollDateGenerator.from_roll_rule(spec.roll_rule)
        new_spec = dataclasses.replace(spec, roll_rule=roll_date_generator)
        asset = FX(**new_spec.__dict__)
    elif type(spec) == AssetCollectionSpec:  # noqa: E721
        asset = AssetCollection(**spec.__dict__)
    elif type(spec) == SwapCollectionSpec:  # noqa: E721
        asset = SwapBucketCollection(**spec.__dict__)
    else:
        raise NotImplementedError(f"Unrecognized asset spec: {spec}")
    return asset
