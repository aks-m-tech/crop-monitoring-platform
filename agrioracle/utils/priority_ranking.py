import numpy as np
import pandas as pd


def rank_fields(fields_data):
    if not fields_data:
        return []
    scored = []
    for i, f in enumerate(fields_data):
        stress_score = {"Healthy": 0, "Mild Stress": 1, "Moderate Stress": 2, "Severe Stress": 3}.get(f.get("stress_level", "Healthy"), 0)
        moisture_score = max(0, 100 - f.get("soil_moisture", 30))
        stage_score = {"Seedling": 1, "Vegetative": 2, "Flowering": 3, "Maturity": 1}.get(f.get("growth_stage", "Vegetative"), 2)
        composite = stress_score * 30 + moisture_score * 0.3 + stage_score * 15
        scored.append((composite, i, f))
    scored.sort(key=lambda x: x[0], reverse=True)
    ranked = []
    for rank, (score, idx, field) in enumerate(scored, 1):
        ranked.append({
            "rank": rank,
            "field_id": field.get("Field_ID", f"Field {idx + 1}"),
            "crop_type": field.get("crop_type", field.get("Crop_Type", "Unknown")),
            "stress_level": field.get("stress_level", "Unknown"),
            "soil_moisture": field.get("soil_moisture", field.get("Soil_Moisture_%", 0)),
            "growth_stage": field.get("growth_stage", field.get("Growth_Stage", "Unknown")),
            "priority": f"Priority {rank}",
            "composite_score": int(composite),
        })
    return ranked
