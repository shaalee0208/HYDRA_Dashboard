            y=[predicted_value],

            mode="markers+text",
            name="Predicted Value",

            marker=dict(
                color=ALERT,
                size=12,
                symbol="diamond"
            ),

            text=[
                f"{predicted_value:.2f}{unit}"
            ],

            textposition="top center",

            textfont=dict(
                color=ALERT
            )

        )

    )

    return apply_chart_theme(
        fig,
        title,
        "Time",
        unit
    )


# ==========================================
# FORECAST VISUALIZATION
# ==========================================

st.markdown("---")

st.markdown("#### 📉 Forecast Visualization")

forecast_ph = create_forecast_chart(
    history,
    "water_pH",
    "pH Prediction Forecast",
    "#A78BFA",
    predicted_ph,
    ""
)

st.plotly_chart(
    forecast_ph,
    use_container_width=True
)


forecast_tds = create_forecast_chart(
    history,
    "TDS",
    "TDS Prediction Forecast",
    PRIMARY,
    predicted_tds,
    " ppm"
)

st.plotly_chart(
    forecast_tds,
    use_container_width=True
)


forecast_temp = create_forecast_chart(
    history,
    "water_temp",
    "Water Temperature Prediction Forecast",
    "#FBBF24",
    predicted_temp,
    " °C"
)

st.plotly_chart(
    forecast_temp,
    use_container_width=True
)


# ==========================================
# MACHINE LEARNING INFORMATION
# ==========================================

st.markdown("---")

st.markdown(
    '<div class="section-title">'
    '🤖 Machine Learning Information'
    '</div>',
    unsafe_allow_html=True
)

st.markdown("""
- **Algorithm:** Linear Regression
- **Prediction Parameters:** Water pH, TDS and water temperature
- **Prediction Horizon:** 5 minutes ahead
- **Input Features:** Current readings and previous five readings
- **Dataset:** Aquaponic water quality sample dataset
""")

st.warning(
    "These predictions are preliminary experimental estimates "
    "based on the sample dataset. The model does not automatically "
    "retrain when new sensor readings arrive. Prediction accuracy "
    "should be validated using actual hydroponic system data."
)


# ==========================================
# FOOTER
# ==========================================

st.markdown(
    """
    <div class="footer">
        <b>HYDRA | Smart Hydroponic Dashboard</b><br>
        Smart Hydroponic Water and Nutrient Monitoring System
    </div>
    """,
    unsafe_allow_html=True
)
