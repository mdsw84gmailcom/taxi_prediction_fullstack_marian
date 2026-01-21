import streamlit as st
import requests
import polyline
import folium
from streamlit_folium import st_folium

APP_NAME = "Taxi Predictor"
API_BASE = "http://127.0.0.1:8000/api/taxi/v1"

st.set_page_config(page_title=APP_NAME, layout="wide")
st.title(APP_NAME)

# ---------------------------------------------------------------
# ROUTE
# ----------------------------------------------------------------
st.header("Find route")

col1, col2 = st.columns(2)
with col1:
    origin = st.text_input("Origin", "Stockholm, Sweden")
with col2:
    destination = st.text_input("Destination", "Arlanda Airport, Sweden")

show_route = st.button("Show route", use_container_width=False)

if show_route:
    try:
        res = requests.post(
            f"{API_BASE}/route",
            json={"origin": origin, "destination": destination},
            timeout=20,
        )
        data = (
            res.json()
            if res.headers.get("content-type", "").startswith("application/json")
            else {}
        )

        if res.status_code != 200:
            st.error(f"Route request failed (HTTP {res.status_code}).")
        elif "error" in data:
            st.error(data["error"])
        else:
            st.session_state["polyline"] = data["polyline"]
            st.session_state["Trip_Distance_km"] = data["distance_km"]
            st.session_state["Trip_Duration_Minutes"] = data["duration_minutes"]
    except Exception as e:
        st.error(f"Route request failed: {e}")

# -----------------------------------------------------------------
# SHOW ROUTE METRICS
# --------------------------------------------------------------------
if (
    "Trip_Distance_km" in st.session_state
    and "Trip_Duration_Minutes" in st.session_state
):
    m1, m2 = st.columns(2)
    m1.metric("Distance (km)", round(float(st.session_state["Trip_Distance_km"]), 2))
    m2.metric(
        "Duration (min)", round(float(st.session_state["Trip_Duration_Minutes"]), 1)
    )
else:
    st.info("Tip: Click *Show route* to autofill distance and duration")

# ------------------------------------------------------------------------
# SHOW MAP
# --------------------------------------------------------------------------
if "polyline" in st.session_state:
    try:
        coords = polyline.decode(st.session_state["polyline"])
        if coords:
            m = folium.Map(location=list(coords[0]), zoom_start=12)
            folium.PolyLine(coords).add_to(m)
            st_folium(m, width=1100, height=528, key="map")
        else:
            st.warning("Could not decode route polyline.")
    except Exception as e:
        st.error(f"Map rendering error: {e}")

st.divider()

# ---------------------------------------------------------------------------
# PREDICTION
# -----------------------------------------------------------------------------
st.header("Predict price")

default_distance = float(st.session_state.get("Trip_Distance_km", 5.0))
default_duration = float(st.session_state.get("Trip_Duration_Minutes", 10.0))

c1, c2 = st.columns(2)
with c1:
    distance_km = st.number_input(
        "Trip Distance (km)", min_value=0.1, value=default_distance
    )
with c2:
    duration_min = st.number_input(
        "Trip Duration (minutes)", min_value=1.0, value=default_duration
    )

c3, c4 = st.columns(2)
with c3:
    passenger_count = st.number_input(
        "Passenger Count", min_value=1, max_value=6, value=1
    )
with c4:
    time_of_day = st.selectbox(
        "Time of Day", ["Morning", "Afternoon", "Evening", "Night"]
    )

predict = st.button("Predict price", type="primary")

if predict:
    payload = {
        "Trip_Distance_km": float(distance_km),
        "Trip_Duration_Minutes": float(duration_min),
        "Passenger_Count": int(passenger_count),
        "Time_of_Day": time_of_day,
    }

    try:
        res = requests.post(
            f"{API_BASE}/predict",
            json=payload,
            timeout=20,
        )
        if res.status_code != 200:
            st.error(f"Prediction failed(HTTP {res.status_code}).")
            st.write(res.text[:300])
        else:
            data = res.json()
            st.success(f"Predicted price: {data['predicted_price']:.2f}")
    except Exception as e:
        st.error(f"Prediction request failed: {e}")
