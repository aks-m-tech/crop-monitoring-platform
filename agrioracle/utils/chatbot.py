import random


RESPONSES = {
    "stress": [
        "Based on the analysis, your crop is experiencing {stress_level} stress. The primary causes are: {reasons}. I recommend: {recommendations}",
        "Your crop shows {stress_level} stress indicators. Key factors: {reasons}. Suggested action: {recommendations}",
    ],
    "irrigation": [
        "For your {crop_type} crop, I recommend applying {water}mm of water within {window}. This is {priority} priority.",
        "The irrigation advisory suggests {water}mm of water for your {crop_type}. Apply within {window}. Priority level: {priority}.",
    ],
    "yield": [
        "Current yield forecast: {without} tons/ha without irrigation, {with} tons/ha with irrigation. Potential improvement: {improvement}%. Yield loss risk: {risk}%.",
        "Yield prediction: {without} tons/ha currently. With recommended irrigation, projected yield is {with} tons/ha ({improvement}% improvement). Risk of loss: {risk}%.",
    ],
    "delay": [
        "Delaying irrigation by 24 hours could increase yield loss risk by 5-10%. For {crop_type} at {stage} stage, timely irrigation is critical to avoid {stress_level}-level stress escalation.",
        "Each day of irrigation delay at {stage} stage can reduce yield potential by approximately 3-5%. Current stress level: {stress_level}. Immediate action recommended.",
    ],
    "resilience": [
        "Your farm's climate resilience score is {score}/100 ({risk} risk). To improve: {recommendations}",
        "Climate resilience assessment: {score}/100. Risk level: {risk}. Recommendations: {recommendations}",
    ],
    "water_savings": [
        "By following AI recommendations, you save {saved}% water ({traditional}mm vs {ai}mm), ${cost}/ha in costs, and {energy} kWh/ha in energy.",
        "Water savings analysis: {saved}% reduction from traditional {traditional}mm to AI-recommended {ai}mm. Cost savings: ${cost}/ha.",
    ],
    "general": [
        "I'm your AgriOracle AI Farm Advisor. I can help with crop stress diagnosis, irrigation planning, yield forecasting, climate resilience assessment, and water savings analysis. What would you like to know?",
        "Welcome to AgriOracle AI! I can analyze your crop health, recommend irrigation schedules, predict yields, and more. Ask me anything about your farm!",
    ],
    "alert": [
        "ALERT: {crop_type} field shows {stress_level} stress. {recommendation} Yield loss risk: {risk}%.",
    ],
}


def get_chatbot_response(user_input, context=None):
    user_input = user_input.lower()
    if context is None:
        context = {}

    if any(word in user_input for word in ["stress", "problem", "wrong", "issue", "sick", "disease"]):
        category = "stress"
    elif any(word in user_input for word in ["water", "irrigat", "how much", "apply"]):
        category = "irrigation"
    elif any(word in user_input for word in ["yield", "harvest", "produce", "output"]):
        category = "yield"
    elif any(word in user_input for word in ["delay", "wait", "late", "postpone"]):
        category = "delay"
    elif any(word in user_input for word in ["resilien", "climate", "weather"]):
        category = "resilience"
    elif any(word in user_input for word in ["saving", "save", "cost", "money", "efficient"]):
        category = "water_savings"
    elif any(word in user_input for word in ["alert", "alarm", "notif", "emergency"]):
        category = "alert"
    elif any(word in user_input for word in ["hello", "hi", "hey", "help", "what can", "capabilities"]):
        category = "general"
    else:
        category = "general"

    templates = RESPONSES.get(category, RESPONSES["general"])
    template = random.choice(templates)

    try:
        response = template.format(**context)
    except KeyError:
        response = random.choice(RESPONSES["general"])

    return response, category


def get_context_from_diagnosis(diagnosis, irrigation, yield_pred, water_savings, resilience, risk, stress):
    return {
        "stress_level": diagnosis.get("stress_level", "Unknown"),
        "reasons": "; ".join(diagnosis.get("reasons", ["No specific causes identified"]))[:200],
        "recommendations": "; ".join(diagnosis.get("recommendations", ["Monitor crop condition"]))[:200],
        "recommendation": diagnosis.get("recommendations", ["Monitor crop condition"])[0] if diagnosis.get("recommendations") else "Monitor",
        "crop_type": diagnosis.get("crop_type", "Unknown"),
        "stage": diagnosis.get("growth_stage", "Unknown"),
        "water": irrigation.get("recommended_water_mm", 0),
        "window": irrigation.get("irrigation_window", "N/A"),
        "priority": irrigation.get("priority", "N/A"),
        "without": yield_pred.get("yield_without_irrigation_tons_per_ha", 0),
        "with": yield_pred.get("yield_with_irrigation_tons_per_ha", 0),
        "improvement": yield_pred.get("improvement_percentage", 0),
        "risk": yield_pred.get("yield_loss_risk_percentage", 0),
        "score": resilience.get("resilience_score", 0),
        "resilience_risk": resilience.get("risk_level", "Unknown"),
        "resilience_recs": "; ".join(resilience.get("recommendations", []))[:200],
        "saved": water_savings.get("water_saved_percentage", 0),
        "traditional": water_savings.get("traditional_irrigation_mm", 0),
        "ai": water_savings.get("ai_recommended_mm", 0),
        "cost": water_savings.get("cost_saved_per_ha_usd", 0),
        "energy": water_savings.get("energy_saved_kwh_per_ha", 0),
        "stress_confidence": stress.get("confidence", 0),
    }
