# VOLTEX AI - Load Optimizer Page
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import joblib
import json
import shap

def show():
    st.title("🔧 VOLTEX AI — Load Optimizer")
    st.markdown("Enter your vehicle details and let AI optimize your load distribution!")
    st.markdown("---")

    @st.cache_resource
    def load_models():
        rf         = joblib.load('data/models/load_optimizer.pkl')
        gb         = joblib.load('data/models/fuel_estimator.pkl')
        scaler     = joblib.load('data/models/scaler.pkl')
        le_vehicle = joblib.load('data/models/le_vehicle.pkl')
        le_road    = joblib.load('data/models/le_road.pkl')
        le_fuel    = joblib.load('data/models/le_fuel.pkl')
        with open('data/processed/feature_cols.json') as f:
            feature_cols = json.load(f)
        return rf, gb, scaler, le_vehicle, le_road, le_fuel, feature_cols

    rf, gb, scaler, le_vehicle, le_road, le_fuel, feature_cols = load_models()

    st.subheader("🚛 Vehicle Information")
    col1, col2, col3 = st.columns(3)

    with col1:
        vehicle_type  = st.selectbox("Vehicle Type", ["Truck","Van","EV","SUV"])
        max_capacity  = st.number_input("Max Capacity (kg)", 500, 20000, 5000, 100)
        current_load  = st.number_input("Current Load (kg)", 100, 20000, 3500, 100)
        fuel_type     = st.selectbox("Fuel Type", ["Diesel","Petrol","Electric"])

    with col2:
        st.markdown("**Load Distribution (%)**")
        front = st.slider("Front %", 5, 60, 25)
        rear  = st.slider("Rear %",  5, 60, 25)
        left  = st.slider("Left %",  5, 60, 25)
        right = 100 - front - rear - left
        st.metric("Right % (auto)", f"{right}%",
                  delta=f"{right-25}% from ideal",
                  delta_color="inverse")

    with col3:
        road_type     = st.selectbox("Road Type", ["Highway","City","Mixed"])
        distance      = st.number_input("Route Distance (km)", 10, 500, 150, 10)
        gradient      = st.slider("Road Gradient (%)", -8, 12, 0)
        speed         = st.number_input("Avg Speed (km/h)", 20, 120, 80, 5)
        tire_pressure = st.slider("Tire Pressure (PSI)", 28, 42, 35)
        temperature   = st.slider("Temperature (C)", -10, 45, 20)

    st.markdown("---")

    if st.button("ANALYZE AND OPTIMIZE", type="primary", use_container_width=True):

        total_dist = front + rear + left + right
        fd  = front / total_dist
        rd  = rear  / total_dist
        ld  = left  / total_dist
        rrd = right / total_dist

        vt_enc = le_vehicle.transform([vehicle_type])[0]
        rt_enc = le_road.transform([road_type])[0]
        ft_enc = le_fuel.transform([fuel_type])[0]

        load_ratio             = current_load / max_capacity
        weight_imbalance_score = (abs(fd-0.25) + abs(rd-0.25) +
                                  abs(ld-0.25) + abs(rrd-0.25))
        front_rear_imbalance   = abs(fd - rd)
        left_right_imbalance   = abs(ld - rrd)
        tire_pressure_safe     = int(30 <= tire_pressure <= 40)
        temp_risk              = abs(temperature - 20) / 20

        features = pd.DataFrame([[
            max_capacity, current_load, load_ratio,
            fd, rd, ld, rrd,
            weight_imbalance_score, front_rear_imbalance, left_right_imbalance,
            distance, gradient, speed,
            tire_pressure, tire_pressure_safe, temperature, temp_risk,
            vt_enc, rt_enc, ft_enc
        ]], columns=feature_cols)

        features_scaled = pd.DataFrame(
            scaler.transform(features), columns=feature_cols)

        pred_class = rf.predict(features_scaled)[0]
        pred_proba = rf.predict_proba(features_scaled)[0]
        pred_fuel  = gb.predict(features_scaled)[0]

        st.subheader("📊 AI Analysis Results")
        r1, r2, r3 = st.columns(3)

        if pred_class == 1:
            r1.success("LOAD OPTIMIZED")
            r1.metric("Status", "OPTIMAL", f"{pred_proba[1]*100:.1f}% confident")
        else:
            r1.error("NOT OPTIMIZED")
            r1.metric("Status", "NEEDS FIXING", f"{pred_proba[0]*100:.1f}% confident")

        r2.metric("Predicted Fuel", f"{pred_fuel:.2f} L/100km")
        r2.metric("Imbalance Score", f"{weight_imbalance_score:.3f}")

        recommended_transfer = weight_imbalance_score * current_load * 0.5
        r3.metric("Recommended Transfer", f"{recommended_transfer:.1f} kg")
        co2 = f"{pred_fuel*26.4:.1f} g/km" if fuel_type != "Electric" else "0 g/km"
        r3.metric("Est. CO2", co2)

        st.markdown("---")
        st.subheader("Load Distribution")
        d1, d2 = st.columns(2)

        with d1:
            st.markdown("**Current**")
            fig = go.Figure(go.Bar(
                x=['Front','Rear','Left','Right'],
                y=[fd*100, rd*100, ld*100, rrd*100],
                marker_color=['#e74c3c' if abs(v-25)>10 else '#2ecc71'
                              for v in [fd*100, rd*100, ld*100, rrd*100]],
                text=[f'{v:.1f}%' for v in [fd*100, rd*100, ld*100, rrd*100]],
                textposition='auto'))
            fig.add_hline(y=25, line_dash="dash", line_color="blue")
            fig.update_layout(height=300, margin=dict(t=10,b=10))
            st.plotly_chart(fig, use_container_width=True)

        with d2:
            st.markdown("**Optimal**")
            fig2 = go.Figure(go.Bar(
                x=['Front','Rear','Left','Right'],
                y=[25,25,25,25],
                marker_color='#2ecc71',
                text=['25%','25%','25%','25%'],
                textposition='auto'))
            fig2.update_layout(height=300, margin=dict(t=10,b=10))
            st.plotly_chart(fig2, use_container_width=True)

        st.markdown("---")
        st.subheader("AI Explanation (SHAP)")
        with st.spinner("Calculating explanation..."):
            explainer = shap.TreeExplainer(rf)
            shap_vals = explainer.shap_values(features_scaled)
            shap_df   = pd.DataFrame({
                'Feature': feature_cols,
                'Impact':  shap_vals[0][:, pred_class]
            }).sort_values('Impact', key=abs, ascending=False).head(5)

            for _, row in shap_df.iterrows():
                direction = "Pushes toward OPTIMIZED" if row['Impact'] > 0 \
                            else "Pushes toward UNOPTIMIZED"
                st.markdown(f"**{row['Feature']}** : `{row['Impact']:+.4f}` — {direction}")

        st.markdown("---")
        st.subheader("Recommendations")
        if pred_class == 0:
            st.warning(f"""
            Load needs optimization!
            - Transfer {recommended_transfer:.0f} kg to lighter side
            - Target 25% on each side
            - Keep tire pressure between 30-40 PSI (current: {tire_pressure} PSI)
            - Expected fuel saving: ~{weight_imbalance_score*2:.1f} L/100km
            """)
        else:
            st.success("Load is well optimized! Keep monitoring tire pressure regularly.")