import os
import httpx

GOOGLE_DIRECTIONS_URL = "https://maps.googleapis.com/maps/api/directions/json"


class GoogleMapsError(Exception):
    pass


async def get_route(origin: str, destination: str) -> dict:
    api_key = os.getenv("GOOGLE_MAPS_API_KEY")
    if not api_key:
        raise GoogleMapsError("Missing: GOOLE_MAPS_API_KEY")

    params = {
        "origin": origin,
        "destination": destination,
        "region": "se",
        "key": api_key,
    }

    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.get(GOOGLE_DIRECTIONS_URL, params=params)
        resp.raise_for_status()
        data = resp.json()

    status = data.get("status")
    if status != "OK":
        raise GoogleMapsError(
            f"Google Directions status: {status} - {data.get('error_message')}"
        )

    route = data["routes"][0]
    leg = route["legs"][0]

    return {
        "distance_meters": leg["distance"]["value"],
        "duration_seconds": leg["duration"]["value"],
        "polyline": route["overview_polyline"]["points"],
    }
