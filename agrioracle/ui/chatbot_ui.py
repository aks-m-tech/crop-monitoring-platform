import streamlit as st
from utils.chatbot import get_chatbot_response, get_context_from_diagnosis


def render_chatbot():
    st.markdown("## 🤖 AI Farm Advisor")
    st.markdown("Your conversational AI assistant for crop management.")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
        st.session_state.chat_context = {}

    if "diagnosis" not in st.session_state:
        st.session_state.diagnosis = None
        st.session_state.irrigation = None
        st.session_state.yield_pred = None
        st.session_state.water_savings = None
        st.session_state.resilience = None
        st.session_state.risk = None
        st.session_state.stress = None

    with st.expander("🔧 Set Context for Advisor", expanded=False):
        st.markdown("Provide field data so the advisor can give personalized answers.")
        col1, col2 = st.columns(2)
        with col1:
            ctx_crop = st.selectbox("Crop Type", ["Wheat", "Rice", "Soybean", "Cotton", "Maize"], key="ctx_crop")
            ctx_stage = st.selectbox("Growth Stage", ["Seedling", "Vegetative", "Flowering", "Maturity"], key="ctx_stage")
            ctx_ndvi = st.slider("NDVI", 0.0, 1.0, 0.4, 0.01, key="ctx_ndvi")
        with col2:
            ctx_moisture = st.slider("Soil Moisture (%)", 0.0, 60.0, 22.0, 0.5, key="ctx_moist")
            ctx_temp = st.slider("Temperature (°C)", 15.0, 45.0, 32.0, 0.5, key="ctx_temp")
            ctx_rain = st.slider("Rainfall (mm)", 0.0, 100.0, 15.0, 1.0, key="ctx_rain")

        if st.button("🔄 Update Context", use_container_width=True):
            from utils.crop_doctor import diagnose_crop
            from utils.moisture_stress import detect_moisture_stress
            from utils.irrigation_advisor import get_irrigation_advice
            from utils.yield_predictor import predict_yield
            from utils.water_savings import calculate_water_savings
            from utils.climate_resilience import calculate_climate_resilience
            from utils.risk_score import calculate_farm_risk

            with st.spinner("Analyzing field data..."):
                st.session_state.diagnosis = diagnose_crop(ctx_ndvi, ctx_moisture, ctx_temp, ctx_rain, ctx_crop, ctx_stage)
                st.session_state.stress = detect_moisture_stress(ctx_ndvi, ctx_moisture, ctx_temp, ctx_rain)
                st.session_state.irrigation = get_irrigation_advice(ctx_ndvi, ctx_moisture, ctx_temp, ctx_rain, ctx_crop, ctx_stage)
                stress_num = {"Healthy": 0, "Mild Stress": 1, "Moderate Stress": 2, "Severe": 3}.get(
                    st.session_state.stress["stress_level"], 0)
                st.session_state.yield_pred = predict_yield(ctx_ndvi, ctx_moisture, ctx_temp, ctx_rain, stress_num)
                st.session_state.water_savings = calculate_water_savings(ctx_crop, st.session_state.irrigation["recommended_water_mm"])
                st.session_state.resilience = calculate_climate_resilience(ctx_ndvi, ctx_moisture, ctx_rain, ctx_temp, ctx_crop)
                st.session_state.risk = calculate_farm_risk(ctx_ndvi, ctx_moisture, ctx_temp, ctx_rain, stress_num)
                st.session_state.chat_context = get_context_from_diagnosis(
                    st.session_state.diagnosis, st.session_state.irrigation, st.session_state.yield_pred,
                    st.session_state.water_savings, st.session_state.resilience, st.session_state.risk,
                    st.session_state.stress,
                )
                st.success("✅ Context updated! You can now ask questions about this field.")

    st.markdown("### 💬 Chat with AgriOracle AI")
    st.markdown("*Ask me about crop stress, irrigation, yield, or anything about your farm.*")

    chat_container = st.container()
    with chat_container:
        for msg in st.session_state.chat_history:
            role = msg["role"]
            content = msg["content"]
            if role == "user":
                st.markdown(f'<div class="chat-message chat-user"><b>🧑‍🌾 You:</b><br>{content}</div>',
                            unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="chat-message chat-bot"><b>🤖 AgriOracle:</b><br>{content}</div>',
                            unsafe_allow_html=True)

    st.markdown("---")
    col1, col2 = st.columns([4, 1])
    with col1:
        user_input = st.text_input("Ask a question...", key="chat_input",
                                   placeholder="e.g., Why is my crop stressed?")
    with col2:
        send_btn = st.button("Send", use_container_width=True, type="primary")

    if send_btn and user_input:
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        with st.spinner("Thinking..."):
            response, category = get_chatbot_response(user_input, st.session_state.chat_context)
            st.session_state.chat_history.append({"role": "bot", "content": response})
        st.rerun()

    if st.session_state.chat_history and st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()

    st.markdown("### 📝 Example Questions")
    examples = [
        "Why is my crop stressed?",
        "How much water should I apply?",
        "What is the yield risk?",
        "What happens if I delay irrigation?",
        "How can I improve climate resilience?",
        "How much water can I save?",
    ]
    cols = st.columns(3)
    for i, example in enumerate(examples):
        with cols[i % 3]:
            if st.button(example, use_container_width=True):
                st.session_state.chat_history.append({"role": "user", "content": example})
                with st.spinner("Thinking..."):
                    response, category = get_chatbot_response(example, st.session_state.chat_context)
                    st.session_state.chat_history.append({"role": "bot", "content": response})
                st.rerun()

    st.markdown("---")
    st.markdown(
        "<p style='text-align:center;color:#888;font-size:0.8rem;'>"
        "AgriOracle AI Farm Advisor uses rule-based NLP with dynamic context from real-time field analysis.</p>",
        unsafe_allow_html=True,
    )
