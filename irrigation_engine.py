from typing import Tuple, Dict


CROP_WATER_REQUIREMENTS: Dict[str, Dict[str, float]] = {
    "Wheat": {"Seedling": 15, "Vegetative": 30, "Flowering": 40, "Maturity": 20},
    "Rice": {"Seedling": 20, "Vegetative": 40, "Flowering": 50, "Maturity": 25},
    "Maize": {"Seedling": 18, "Vegetative": 35, "Flowering": 45, "Maturity": 22},
    "Soybean": {"Seedling": 12, "Vegetative": 28, "Flowering": 35, "Maturity": 18},
    "Cotton": {"Seedling": 10, "Vegetative": 25, "Flowering": 38, "Maturity": 15},
}

CROP_DEFAULTS = {"Wheat": 25, "Rice": 35, "Maize": 30, "Soybean": 25, "Cotton": 22}


def compute_irrigation_requirement(
    crop: str,
    growth_stage: str,
    soil_moisture: float,
    ndvi: float,
    temperature: float = 25.0,
    humidity: float = 60.0,
    rainfall: float = 0.0,
) -> dict:
    stage_water = CROP_WATER_REQUIREMENTS.get(crop, {}).get(
        growth_stage, CROP_DEFAULTS.get(crop, 25)
    )
    moisture_deficit = max(0.0, 1.0 - soil_moisture / 100.0)
    temp_factor = min(1.5, max(0.5, temperature / 25.0))
    humidity_factor = max(0.6, 1.0 - humidity / 200.0)
    ndvi_factor = max(0.3, 1.0 - ndvi)
    rainfall_credit = min(rainfall * 0.8, stage_water * 0.5)

    gross_requirement = (
        stage_water * moisture_deficit * temp_factor * humidity_factor * (0.5 + ndvi_factor)
    )
    net_requirement = max(0.0, gross_requirement - rainfall_credit)
    net_requirement = round(net_requirement, 1)

    if net_requirement <= 5:
        timing = "No irrigation needed"
        urgency = "Low"
        risk_level = "Low"
    elif net_requirement <= 20:
        timing = "Irrigate within 48 hours"
        urgency = "Medium"
        risk_level = "Moderate"
    else:
        timing = "Urgent irrigation required"
        urgency = "High"
        risk_level = "High"

    return {
        "water_requirement_mm": net_requirement,
        "irrigation_timing": timing,
        "urgency": urgency,
        "risk_level": risk_level,
        "moisture_deficit_pct": round(moisture_deficit * 100, 1),
        "base_stage_requirement_mm": stage_water,
        "rainfall_credit_mm": round(rainfall_credit, 1),
    }


def format_irrigation_report(result: dict) -> str:
    lines = [
        f"Irrigation Advisory Report",
        f"{'=' * 40}",
        f"Water Requirement: {result['water_requirement_mm']} mm",
        f"Irrigation Timing: {result['irrigation_timing']}",
        f"Urgency: {result['urgency']}",
        f"Risk Level: {result['risk_level']}",
        f"Moisture Deficit: {result['moisture_deficit_pct']}%",
        f"Base Stage Requirement: {result['base_stage_requirement_mm']} mm",
        f"Rainfall Credit: {result['rainfall_credit_mm']} mm",
    ]
    return "\n".join(lines)
