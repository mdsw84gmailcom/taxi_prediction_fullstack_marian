import streamlit as st
import requests
import polyline
import folium
from streamlit_folium import st_folium

APP_NAME = "Taxi Predictor"
API_BASE = "http://127.0.0.1:8000/api/taxi/v1"

st.set_page_config(page_title=APP_NAME, layout="wide")
st.title(APP_NAME)


# ------------------------------------------
# HELPERS
# --------------------------------------------
def normalize_place(raw: str) -> str:
    """Uses casefold for case sensitive."""
    s = (raw or "").strip()
    if not s:
        return ""

    s_cf = s.casefold()
    if "sweden" in s_cf or "sverige" in s_cf:
        return s

    return f"{s}, Sweden"


def safe_json(res: requests.Response) -> dict:
    """Safetly parse json responses"""
    ctype = (res.headers.get("Content-type") or "").casefold()
    if "application/json" in ctype:
        try:
            return res.json()
        except Exception:
            return {}
    return {}


def api_post(path: str, payload: dict, timeout: int = 20) -> tuple[int, dict, str]:
    res = requests.post(f"{API_BASE}{path}", json=payload, timeout=timeout)
    data = safe_json(res)
    text_snippet = (res.text) or ""[:500]
    return res.status_code, data, text_snippet


def clear_results() -> None:
    """Clear stored route and prediction results"""
    for k in [
        "polyline",
        "Trip_Distance_km",
        "Trip_Durations_Minutes, predicted_price",
    ]:
        st.session_state.pop(k, None)


if st.button("Reset / clear"):
    clear_results()
    st.rerun()


st.caption(
    "Trips are supported within Sweden. Just enter the place/city"
    "(e.g. 'Uppsala' -> 'Arlanda airport')"
)

# ---------------------------------------------------------------
# MAIN FLOW
# ----------------------------------------------------------------
st.header("Plan a trip (A -> B) and get a price")

with st.form("route_price_form"):
    col1, col2 = st.columns(2)
    with col1:
        origin = st.text_input("Origin", "Stockholm")
    with col2:
        destination = st.text_input("Destination", "Arlanda Airport")

    with st.expander("Advanced (optional)"):
        passenger_count = st.number_input(
            "Passenger Count", min_value=1, max_value=6, value=1
        )
        time_of_day = st.selectbox(
            "Time of Day", ["Morning", "Afternoon", "Evening", "Night"]
        )

    submitted = st.form_submit_button("Calculate route + price", type="primary")

if submitted:
    # Enter validation
    if len((origin or "").strip()) < 2 or len((destination or "").strip()) < 2:
        st.error("Please enter at least 2 characters for both origin and destionation.")
        st.stop()

    if (origin or "").strip().casefold() == (destination or "").strip().casefold():
        st.warning("Origin and destination look identical. Please double-check.")

    origin_full = normalize_place(origin)
    destination_full = normalize_place(destination)

    if not origin_full or not destination_full:
        st.error("Please provide both origin and destination.")

    # ROUTE----------
    with st.spinner("Fetching route (A -> B).."):
        try:
            status, data, text = api_post(
                "/route",
                {"origin": origin_full, "destination": destination_full},
            )

            if status != 200:
                st.error("Failed to fetch route. Please try again")
                st.write(text)
                st.stop()

            if "error" in data:
                st.error(data["error"])
                st.info(
                    "Tip: Try a more specific location in Sweden "
                    "(e.g. 'Central Station, Stockholm')."
                )
                st.stop()

            st.session_state["polyline"] = data.get("polyline")
            st.session_state["Trip_Distance_km"] = data.get("distance_km")
            st.session_state["Trip_Duration_Minutes"] = data.get("duration_minutes")

        except requests.exceptions.Timeout:
            st.error("The route service time out. Please try again.")
            st.stop()
        except requests.exceptions.ConnectionError:
            st.error("The service is currently unavailable. Please try again later.")
            st.stop()
        except Exception as e:
            st.error(f"Route request failed: {e}")
            st.stop()


# PREDICT
with st.spinner("Predicting price..."):
    try:
        distance_km = float(st.session_state.get("Trip_Distance_km") or 0)
        duration_min = float(st.session_state.get("Trip_Duration_Minutes") or 0)

        if distance_km <= 0 or duration_min <= 0:
            st.warning("Invalid distance or duration. Prediction skipped.")
            st.stop()

        payload = {
            "Trip_Distance_km": distance_km,
            "Trip_Duration_Minutes": duration_min,
            "Passenger_Count": int(passenger_count),
            "Time_of_Day": time_of_day,
        }

        status, pred, text = api_post("/predict", payload)

        if status != 200:
            st.error("Failed to predict price.")
            st.write(text)
            st.stop()

        if "predicted_price" not in pred:
            st.error("Prediction response did not include 'predicted_price'.")
            st.write(pred)
            st.stop()

        st.session_state["predicted_price"] = float(pred["predicted_price"])

    except requests.exceptions.Timeout:
        st.error("The prediction service timed out. Please try again.")
        st.stop()
    except requests.exceptions.ConnectionError:
        st.error("The service is currently unavailable. Please try again later.")
        st.stop()
    except Exception as e:
        st.error(f"Prediction request failed: {e}")
        st.stop()

st.divider()

# -----------------------------------------------------------------
# RESULTS
# --------------------------------------------------------------------
st.header("Results")

r1, r2, r3 = st.columns(3)

r1.metric(
    "Distance (km)",
    (
        f"{float(st.session_state.get('Trip_Distance_km', 0)):.2f}"
        if "Trip_Distance_km" in st.session_state
        else "-"
    ),
)
r2.metric(
    "Duration (min)",
    (
        f"{float(st.session_state.get('Trip_Duration_Minutes', 0)):.1f}"
        if "Trip_Duration_Minutes" in st.session_state
        else "-"
    ),
)
r3.metric(
    "Predicted price",
    (
        f"{float(st.session_state.get('predicted_price', 0)):.2f}"
        if "predicted_price" in st.session_state
        else "-"
    ),
)

# ------------------------------------------------------------------
# MAP
# ------------------------------------------------------------------
st.subheader("Map")

if st.session_state.get("polyline"):
    try:
        coords = polyline.decode(st.session_state["polyline"])
        m = folium.Map(location=list(coords[0]), zoom_start=12)

        folium.PolyLine(coords, weight=5).add_to(m)
        folium.Marker(
            coords[0], tooltip="origin", icon=folium.Icon(color="green")
        ).add_to(m)
        folium.Marker(
            coords[-1], tooltip="Destination", icon=folium.Icon(color="red")
        ).add_to(m)

        st_folium(m, width=1100, height=528)
    except Exception as e:
        st.error(f"Map rendering error: {e}")
else:
    st.info("Enter origin and destination to display the route.")
