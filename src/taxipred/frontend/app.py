import streamlit as st
import requests
import polyline
import folium
from streamlit_folium import st_folium

st.title("Taxi Predictor")

st.subheader("Show route")

origin = st.text_input("Origin", "Stockholm, Sweden")
destination = st.text_input("Destination", "Arlanda Airport, Sweden")

# Calls API
if st.button("Show route"):
    res = requests.post(
        "http://127.0.0.1:8000/api/taxi/v1/route",
        json={"origin": origin, "destination": destination},
        timeout=20,
    )
    data = res.json()

    if "error" in data:
        st.error(data["error"])
    else:
        st.session_state["polyline"] = data["polyline"]
        st.session_state["Trip_Distance_km"] = data["distance_km"]
        st.session_state["Trip_Duration_Minutes"] = data["duration_minutes"]

if (
    "Trip_Distance_km" in st.session_state
    and "Trip_Duration_Minutes" in st.session_state
):
    st.info(
        f"Distance: {st.session_state['Trip_Distance_km']} km | "
        f"Duration: {st.session_state['Trip_Duration_Minutes']} minutes"
    )

# Show info and map
if "polyline" in st.session_state:
    coords = polyline.decode(st.session_state["polyline"])
    m = folium.Map(location=list(coords[0]), zoom_start=12)
    folium.PolyLine(coords).add_to(m)
    st_folium(m, width=700, height=500, key="map")


st.subheader("Predict price")

distance_km = float(st.session_state.get("Trip_Distance_km", 5.0))
duration_min = float(st.session_state.get("Trip_Duration_Minutes", 10.0))

passenger_count = st.number_input("Passenger Count", min_value=1, max_value=6, value=1)

time_of_day = st.selectbox("Time of Day", ["Morning", "Afternoon", "Evening", "Night"])

# Predict price
if st.button("Predict price"):
    payload = {
        "Trip_Distance_km": distance_km,
        "Trip_Duration_Minutes": duration_min,
        "Passenger_Count": int(passenger_count),
        "Time_of_Day": time_of_day,
    }

    res = requests.post(
        "http://127.0.0.1:8000/api/taxi/v1/predict",
        json=payload,
        timeout=20,
    )
    st.write("Predict status:", res.status_code)
    st.write("Predict response (first 300 chars):", res.text[:300])
    data = (
        res.json()
        if res.headers.get("content-type", "").startswith("application/json")
        else None
    )

    if data and "predicted_price" in data:
        st.success(f"Predicted price: {data['predicted_price']:.2f}")
    else:
        st.error("Predict did not return JSON. See debug output above.")
