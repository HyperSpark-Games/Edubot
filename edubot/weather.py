from .http import get_json


_WEATHER = {0: "Clear sky", 1: "Mostly clear", 2: "Partly cloudy", 3: "Overcast",
            45: "Fog", 48: "Freezing fog", 51: "Light drizzle", 53: "Drizzle",
            55: "Heavy drizzle", 56: "Freezing drizzle", 57: "Freezing drizzle",
            61: "Light rain", 63: "Rain", 65: "Heavy rain", 66: "Freezing rain",
            67: "Freezing rain", 71: "Light snow", 73: "Snow", 75: "Heavy snow",
            77: "Snow grains", 80: "Light rain showers", 81: "Rain showers",
            82: "Heavy rain showers", 85: "Snow showers", 86: "Heavy snow showers",
            95: "Thunderstorm", 96: "Thunderstorm with hail", 99: "Thunderstorm with hail"}


def weather(city):
    # First I find the city coordinates, then I ask for weather at that location.
    geo = get_json("https://geocoding-api.open-meteo.com/v1/search", {
        "name": city, "count": 1, "language": "en", "format": "json"})
    places = geo.get("results", [])
    if not places:
        return "Location not found. Try a larger nearby city."
    place = places[0]
    forecast = get_json("https://api.open-meteo.com/v1/forecast", {
        "latitude": place["latitude"], "longitude": place["longitude"],
        "current": "temperature_2m,apparent_temperature,relative_humidity_2m,weather_code,wind_speed_10m",
        "timezone": "auto"})
    current = forecast["current"]
    location = ", ".join(str(place[key]) for key in ("name", "admin1", "country") if place.get(key))
    condition = _WEATHER.get(current["weather_code"], "Unknown conditions")
    return (f"{location} — {condition}\nTemperature {current['temperature_2m']} °C, "
            f"feels like {current['apparent_temperature']} °C\n"
            f"Humidity {current['relative_humidity_2m']}%, wind {current['wind_speed_10m']} km/h\n"
            f"Local time {current['time']} · Open-Meteo")
