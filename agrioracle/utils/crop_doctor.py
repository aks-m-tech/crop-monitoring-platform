import numpy as np
import pandas as pd
from utils.models import CROP_THRESHOLDS, STRESS_LEVELS


def diagnose_crop(ndvi, soil_moisture, temperature, rainfall, crop_type, growth_stage):
    thresholds = CROP_THRESHOLDS.get(crop_type, CROP_THRESHOLDS["Wheat"])
    reasons = []
    impacts = []
    recommendations = []
    stress_score = 0

    if ndvi < thresholds["ndvi_min"]:
        reasons.append(f"Low NDVI detected ({ndvi:.2f}, threshold: {thresholds['ndvi_min']})")
        stress_score += 2
    elif ndvi < thresholds["ndvi_min"] * 1.2:
        reasons.append(f"NDVI slightly below optimal ({ndvi:.2f})")
        stress_score += 1

    if soil_moisture < thresholds["moisture_min"]:
        reasons.append(f"Soil moisture below critical threshold ({soil_moisture:.1f}%, need {thresholds['moisture_min']}%)")
        stress_score += 3
    elif soil_moisture < thresholds["moisture_min"] * 1.3:
        reasons.append(f"Soil moisture below optimal ({soil_moisture:.1f}%)")
        stress_score += 1

    if temperature > thresholds["temp_max"]:
        reasons.append(f"High temperature stress ({temperature:.1f}°C, max: {thresholds['temp_max']}°C)")
        stress_score += 2
    elif temperature > thresholds["temp_max"] - 5:
        reasons.append(f"Temperature approaching stress threshold ({temperature:.1f}°C)")
        stress_score += 1

    if rainfall < thresholds["rain_min"]:
        reasons.append(f"Rainfall deficiency detected ({rainfall:.1f}mm, need {thresholds['rain_min']}mm)")
        stress_score += 2

    if ndvi < 0.2 and soil_moisture < 15:
        impacts.append("Severe reduction in photosynthetic activity")
        impacts.append("Significant crop growth impairment")
        impacts.append("High risk of permanent yield damage")
        recommendations.append("Apply emergency irrigation of 50mm immediately")
        recommendations.append("Consider foliar nutrient spray to support recovery")
    elif stress_score >= 4:
        impacts.append("Reduced photosynthesis efficiency")
        impacts.append("Slower crop growth rate")
        impacts.append("Increased risk of yield reduction")
        recommendations.append(f"Apply {max(35, int(thresholds['moisture_min'] * 1.5))} mm irrigation within 24 hours")
        if temperature > thresholds["temp_max"]:
            recommendations.append("Consider shade net or mist cooling during peak heat")
    elif stress_score >= 2:
        impacts.append("Mild reduction in photosynthetic activity")
        impacts.append("Slight growth retardation possible")
        recommendations.append(f"Apply {max(20, int(thresholds['moisture_min']))} mm irrigation within 48 hours")
        recommendations.append("Monitor crop for pest and disease outbreak")
    else:
        impacts.append("Crop is in healthy condition")
        impacts.append("Optimal growth conditions")
        recommendations.append("Continue regular irrigation schedule")
        recommendations.append("No immediate intervention required")

    total_possible = 9
    stress_pct = min(100, int((stress_score / total_possible) * 100))

    if stress_score >= 5:
        stress_label = "Severe"
    elif stress_score >= 3:
        stress_label = "Moderate"
    elif stress_score >= 1:
        stress_label = "Mild"
    else:
        stress_label = "Healthy"

    return {
        "stress_level": stress_label,
        "stress_score": stress_pct,
        "reasons": reasons,
        "impacts": impacts,
        "recommendations": recommendations,
        "ndvi": ndvi,
        "soil_moisture": soil_moisture,
        "temperature": temperature,
        "rainfall": rainfall,
        "crop_type": crop_type,
        "growth_stage": growth_stage,
    }


def generate_natural_language_report(diagnosis):
    lines = []
    lines.append(f"  CROP DIAGNOSIS REPORT")
    lines.append(f"  ======================")
    lines.append(f"")
    lines.append(f"  Crop: {diagnosis['crop_type']}")
    lines.append(f"  Growth Stage: {diagnosis['growth_stage']}")
    lines.append(f"  Stress Level: {diagnosis['stress_level']}")
    lines.append(f"  Stress Index: {diagnosis['stress_score']}/100")
    lines.append(f"")
    lines.append(f"  Reasons for Stress:")
    for r in diagnosis['reasons']:
        lines.append(f"    - {r}")
    lines.append(f"")
    lines.append(f"  Impact on Crop:")
    for imp in diagnosis['impacts']:
        lines.append(f"    - {imp}")
    lines.append(f"")
    lines.append(f"  Recommended Actions:")
    for rec in diagnosis['recommendations']:
        lines.append(f"    - {rec}")
    return "\n".join(lines)
