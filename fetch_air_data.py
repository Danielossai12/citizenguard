import requests
import os

def get_air_quality(city: str, limit: int = 5) -> dict:
    url = "https://api.openaq.org/v3/locations"
    params = {
        "name": city,
        "limit": limit,
    }
    try:
        headers = {"X-API-Key": os.environ.get("OPENAQ_API_KEY", "")}
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()

        if not data.get("results"):
            return {"error": f"No air quality data found for {city}"}

        locations = []
        for loc in data["results"]:
            datetime_last = loc.get("datetimeLast") or {}
            entry = {
                "location_name": loc.get("name", "Unknown"),
                "last_updated": datetime_last.get("local", "N/A"),
                "sensors": []
            }
            for sensor in loc.get("sensors", []):
                param = sensor.get("parameter") or {}
                entry["sensors"].append({
                    "parameter": param.get("displayName", param.get("name", "unknown")),
                    "unit": param.get("units", ""),
                    "last_value": sensor.get("lastValue", None)
                })
            locations.append(entry)

        return {"city": city, "total_locations": len(locations), "locations": locations}

    except requests.exceptions.RequestException as e:
        return {"error": f"API request failed: {str(e)}"}


def format_for_prompt(air_data: dict) -> str:
    if "error" in air_data:
        return f"No data available: {air_data['error']}"

    lines = [f"Air Quality Data for {air_data['city']} ({air_data['total_locations']} stations):"]
    lines.append("-" * 60)

    for loc in air_data["locations"]:
        lines.append(f"\nStation: {loc['location_name']}")
        lines.append(f"Last Updated: {loc['last_updated']}")
        if loc["sensors"]:
            for sensor in loc["sensors"]:
                val = sensor['last_value']
                val_str = f"{val:.2f} {sensor['unit']}" if val is not None else "No reading"
                lines.append(f"  - {sensor['parameter']}: {val_str}")
        else:
            lines.append("  - No sensor readings available")

    return "\n".join(lines)


if __name__ == "__main__":
    print("Fetching air quality data for Accra...")
    data = get_air_quality("Accra")
    print(format_for_prompt(data))