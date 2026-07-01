import datetime


def generate_alert(crop_type, stress_level, recommendation, yield_loss_risk, field_id="FLD-0000"):
    severity_emoji = {"Healthy": "✅", "Mild Stress": "⚠️", "Moderate Stress": "⚡", "Severe": "🚨"}
    emoji = severity_emoji.get(stress_level, "📡")
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    alert_text = f"""
{emoji} AGRIORACLE ALERT SYSTEM
═══════════════════════════════
Alert Generated: {timestamp}
Field ID: {field_id}

Crop: {crop_type}
Stress Level: {stress_level.upper()}

Recommendation:
{recommendation}

Predicted Yield Loss Risk: {yield_loss_risk}%

Action Required: {'IMMEDIATE' if stress_level in ['Severe', 'Moderate Stress'] else 'MONITOR'}
═══════════════════════════════
"""
    whatsapp_text = f"AgriOracle Alert\nCrop: {crop_type}\nStress: {stress_level}\nRecommendation: {recommendation}\nYield Loss Risk: {yield_loss_risk}%"
    sms_text = f"AgriOracle: {crop_type} - {stress_level}. {recommendation}. Yield Risk: {yield_loss_risk}%."
    email_subject = f"🚨 AgriOracle Alert: {crop_type} - {stress_level} Stress Detected"
    email_body = f"""
<html>
<body style="font-family: Arial, sans-serif;">
<h2 style="color: #d32f2f;">🚨 AgriOracle Crop Alert</h2>
<p><strong>Field:</strong> {field_id}</p>
<p><strong>Crop:</strong> {crop_type}</p>
<p><strong>Stress Level:</strong> <span style="color: {'#d32f2f' if stress_level in ['Severe', 'Moderate Stress'] else '#f57c00'}; font-weight: bold;">{stress_level}</span></p>
<p><strong>Recommendation:</strong> {recommendation}</p>
<p><strong>Predicted Yield Loss Risk:</strong> {yield_loss_risk}%</p>
<hr>
<p><strong>Timestamp:</strong> {timestamp}</p>
<p style="color: #666;">This is an automated alert from AgriOracle AI Platform.</p>
</body>
</html>
"""
    return {
        "alert_text": alert_text,
        "whatsapp_text": whatsapp_text,
        "sms_text": sms_text,
        "email_subject": email_subject,
        "email_body": email_body,
        "timestamp": timestamp,
    }
