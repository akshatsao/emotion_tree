from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


FactorValue = float


@dataclass(frozen=True)
class TreeInternalState:
    sap_flow: FactorValue
    growth_rate: FactorValue
    canopy_temperature_delta: FactorValue
    chlorophyll_activity: FactorValue


@dataclass(frozen=True)
class TreeExternalState:
    vpd: FactorValue
    soil_moisture_tension: FactorValue
    light_exposure: FactorValue
    soil_ec: FactorValue


@dataclass(frozen=True)
class TreePhysiology:
    internal: TreeInternalState
    external: TreeExternalState

    def as_flat_dict(self) -> Dict[str, FactorValue]:
        return {
            "sap_flow": self.internal.sap_flow,
            "growth_rate": self.internal.growth_rate,
            "canopy_temperature_delta": self.internal.canopy_temperature_delta,
            "chlorophyll_activity": self.internal.chlorophyll_activity,
            "vpd": self.external.vpd,
            "soil_moisture_tension": self.external.soil_moisture_tension,
            "light_exposure": self.external.light_exposure,
            "soil_ec": self.external.soil_ec,
        }


def clamp_factor(value: float) -> FactorValue:
    if value < 0.0:
        return 0.0
    if value > 1.0:
        return 1.0
    return float(value)


def build_tree_physiology(
    sap_flow: float,
    growth_rate: float,
    canopy_temperature_delta: float,
    chlorophyll_activity: float,
    vpd: float,
    soil_moisture_tension: float,
    light_exposure: float,
    soil_ec: float,
) -> TreePhysiology:
    internal = TreeInternalState(
        sap_flow=clamp_factor(sap_flow),
        growth_rate=clamp_factor(growth_rate),
        canopy_temperature_delta=clamp_factor(canopy_temperature_delta),
        chlorophyll_activity=clamp_factor(chlorophyll_activity),
    )
    external = TreeExternalState(
        vpd=clamp_factor(vpd),
        soil_moisture_tension=clamp_factor(soil_moisture_tension),
        light_exposure=clamp_factor(light_exposure),
        soil_ec=clamp_factor(soil_ec),
    )
    return TreePhysiology(internal=internal, external=external)

