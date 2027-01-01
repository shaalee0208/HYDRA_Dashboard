# ==========================================
# THINGSPEAK CONNECTION
# ==========================================
channel_id, read_api_key = get_thingspeak_credentials()

st.markdown("#### ☁️ ThingSpeak Live Connection")

refresh_col, connection_col = st.columns(
    [0.22, 0.78]
)

with refresh_col:

    if st.button(
        "🔄 Refresh Live Data",
        width="stretch"
    ):

        load_thingspeak_data.clear()
        st.rerun()


try:

    if channel_id:

        with st.spinner("Retrieving ThingSpeak records..."):

            live_df = load_thingspeak_data(
                channel_id,
                read_api_key,
                results=8000
            )

        live_error = None

    else:

        live_df = pd.DataFrame()
        live_error = None

except Exception as error:

    live_df = pd.DataFrame()
    live_error = str(error)


live_available = not live_df.empty

latest_live = (
    live_df.iloc[-1]
    if live_available
    else None
)


with connection_col:

    if live_available:

        st.success(
            f"Connected to ThingSpeak | "
            f"{len(live_df):,} records retrieved | "
            f"Latest update: "
            f"{latest_live['Timestamp'].strftime('%d %b %Y, %H:%M:%S')}"
        )

    elif not channel_id:

        st.warning(
            "ThingSpeak credentials are not configured. "
            "Add channel_id and read_api_key under Streamlit Secrets."
        )

    elif live_error:

        st.error(
            f"Unable to retrieve ThingSpeak data: {live_error}"
        )

    else:

        st.warning(
            "ThingSpeak is configured, but no feed records are available."
        )


if not live_available:

    st.error(
        "Dashboard requires ThingSpeak data. "
        "Please check the channel credentials and connection."
    )

    st.stop()
