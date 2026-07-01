import streamlit as st
from utils.alert_system import generate_alert


def render_alerts():
    st.markdown("## 🔔 Alert System")
    st.markdown("Configure and send crop stress alerts via WhatsApp, SMS, and Email.")

    col1, col2 = st.columns(2)
    with col1:
        crop_type = st.selectbox("Crop Type", ["Wheat", "Rice", "Soybean", "Cotton", "Maize"],
                                 key="al_crop")
        stress_level = st.selectbox("Stress Level", ["Healthy", "Mild Stress", "Moderate Stress", "Severe"],
                                    key="al_stress")
        field_id = st.text_input("Field ID", "FLD-2024-001")

    with col2:
        recommendation = st.text_area("Recommendation",
                                      "Apply 40 mm irrigation within 24 hours")
        yield_loss = st.slider("Predicted Yield Loss Risk (%)", 0, 100, 25)

    st.markdown("### 📨 Alert Channels")
    channels = st.multiselect(
        "Select Alert Channels",
        ["📱 WhatsApp", "📧 Email", "📟 SMS"],
        default=["📧 Email"],
    )

    if st.button("🚨 Generate Alert", use_container_width=True, type="primary"):
        alert = generate_alert(crop_type, stress_level, recommendation, yield_loss, field_id)

        tab1, tab2, tab3, tab4 = st.tabs(["📋 Full Alert", "📱 WhatsApp", "📧 Email", "📟 SMS"])

        with tab1:
            st.text_area("Alert Output", alert["alert_text"], height=200)

        with tab2:
            st.markdown("**WhatsApp Message Preview:**")
            st.info(alert["whatsapp_text"])
            if "📱 WhatsApp" in channels:
                st.success("✅ WhatsApp alert ready for dispatch")
            else:
                st.warning("WhatsApp channel not selected")

        with tab3:
            st.markdown("**Email Subject:**")
            st.code(alert["email_subject"])
            st.markdown("**Email Body Preview:**")
            st.components.v1.html(alert["email_body"], height=300, scrolling=True)
            if "📧 Email" in channels:
                st.success("✅ Email alert ready for dispatch")
            else:
                st.warning("Email channel not selected")

        with tab4:
            st.markdown("**SMS Preview:**")
            st.info(alert["sms_text"])
            if "📟 SMS" in channels:
                st.success("✅ SMS alert ready for dispatch")
            else:
                st.warning("SMS channel not selected")

        st.markdown("---")
        st.markdown(f"**Alert Timestamp:** {alert['timestamp']}")
        st.markdown(f"**Status:** Ready to send via {', '.join(channels) if channels else 'No channels selected'}")

    st.markdown("---")
    st.markdown("### ⚙️ Alert Configuration")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.number_input("Alert Threshold (Stress Score Min)", 0, 100, 50)
    with col2:
        st.time_input("Daily Alert Time", value=None)
    with col3:
        st.checkbox("Enable Automatic Alerts", value=True)

    st.markdown(
        "<p style='text-align:center;color:#888;font-size:0.8rem;'>"
        "Alerts can be integrated with Twilio (SMS), Twilio WhatsApp API, and SMTP email services.</p>",
        unsafe_allow_html=True,
    )
