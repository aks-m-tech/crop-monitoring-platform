import pandas as pd
import numpy as np
from utils.crop_doctor import diagnose_crop
from utils.moisture_stress import detect_moisture_stress
from utils.irrigation_advisor import get_irrigation_advice
from utils.yield_predictor import predict_yield
from utils.priority_ranking import rank_fields


STRESS_MAP = {"Healthy": 0, "Mild Stress": 1, "Moderate Stress": 2, "Severe": 3}


def analyze_csv(file_path):
    df = pd.read_csv(file_path)
    required = ["Field_ID", "Crop_Type", "NDVI", "Soil_Moisture_%", "Temperature_C", "Rainfall_mm"]
    for col in required:
        if col not in df.columns:
            raise ValueError(f"Missing required column: {col}")
    
    results = []
    fields_for_ranking = []
    
    for _, row in df.iterrows():
        ndvi = float(row.get("NDVI", 0.5))
        moisture = float(row.get("Soil_Moisture_%", 30))
        temp = float(row.get("Temperature_C", 28))
        rainfall = float(row.get("Rainfall_mm", 40))
        crop_type = str(row.get("Crop_Type", "Wheat"))
        field_id = str(row.get("Field_ID", "Unknown"))
        growth_stage = str(row.get("Growth_Stage", "Vegetative")) if "Growth_Stage" in df.columns else "Vegetative"
        
        diagnosis = diagnose_crop(ndvi, moisture, temp, rainfall, crop_type, growth_stage)
        stress = detect_moisture_stress(ndvi, moisture, temp, rainfall)
        irrigation = get_irrigation_advice(ndvi, moisture, temp, rainfall, crop_type, growth_stage)
        stress_num = STRESS_MAP.get(stress["stress_level"], 0)
        yield_pred = predict_yield(ndvi, moisture, temp, rainfall, stress_num)
        
        fields_for_ranking.append({
            "Field_ID": field_id,
            "crop_type": crop_type,
            "stress_level": stress["stress_level"],
            "soil_moisture": moisture,
            "growth_stage": growth_stage,
        })
        
        results.append({
            "Field_ID": field_id,
            "Crop_Type": crop_type,
            "Growth_Stage": growth_stage,
            "NDVI": ndvi,
            "Soil_Moisture_%": moisture,
            "Temperature_C": temp,
            "Rainfall_mm": rainfall,
            "Stress_Level": stress["stress_level"],
            "Stress_Score": stress["composite_stress_score"],
            "Recommended_Water_mm": irrigation["recommended_water_mm"],
            "Irrigation_Priority": irrigation["priority"],
            "Irrigation_Window": irrigation["irrigation_window"],
            "Yield_Without_Irrigation": yield_pred["yield_without_irrigation_tons_per_ha"],
            "Yield_With_Irrigation": yield_pred["yield_with_irrigation_tons_per_ha"],
            "Yield_Improvement_%": yield_pred["improvement_percentage"],
            "Yield_Loss_Risk_%": yield_pred["yield_loss_risk_percentage"],
            "Diagnosis": diagnosis["stress_level"],
            "Recommendation": "; ".join(diagnosis["recommendations"]),
        })
    
    ranking = rank_fields(fields_for_ranking)
    return {
        "results": results,
        "summary_df": pd.DataFrame(results),
        "ranking": ranking,
    }
