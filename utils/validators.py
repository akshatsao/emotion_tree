from __future__ import annotations

from typing import Tuple


def validate_name(raw_name: str) -> str:
    name = raw_name.strip()
    if not name:
        raise ValueError("Please enter your name.")
    if len(name) > 60:
        raise ValueError("Please use a shorter name.")
    return name


def validate_age(raw_age: int) -> int:
    if raw_age <= 0:
        raise ValueError("Age must be a positive number.")
    if raw_age < 10 or raw_age > 120:
        raise ValueError("Please enter an age between 10 and 120.")
    return raw_age


def validate_factor(value: float, label: str) -> float:
    if value < 0.0 or value > 1.0:
        raise ValueError(f"{label} must stay between 0.0 and 1.0.")
    return float(value)


def validate_manual_inputs(
    sap_flow: float,
    vpd: float,
    canopy_temperature_delta: float,
    soil_moisture: float,
    growth_rate: float,
) -> Tuple[float, float, float, float, float]:
    sap_flow_v = validate_factor(sap_flow, "Sap flow")
    vpd_v = validate_factor(vpd, "VPD")
    canopy_v = validate_factor(canopy_temperature_delta, "Canopy temperature")
    soil_m_v = validate_factor(soil_moisture, "Soil moisture")
    growth_v = validate_factor(growth_rate, "Growth rate")
    return sap_flow_v, vpd_v, canopy_v, soil_m_v, growth_v

