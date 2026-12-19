"""Present and forecast weather lookup using OpenWeatherMap API (with Open-Meteo fallback)."""

from datetime import datetime, timedelta
import ipaddress
import json
import os
import urllib.error
import urllib.parse
import urllib.request

from Dictionaries.Locations import LocationMapping as locations

# Optional API key for OpenWeatherMap. When unset, the module automatically uses Open-Meteo
# (free open-source weather API requiring no key).
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "").strip()
OPENWEATHER_BASE_URL = os.getenv(
    "OPENWEATHER_BASE_URL", "https://api.openweathermap.org/data/2.5"
)
OPEN_METEO_URL = os.getenv("OPEN_METEO_URL", "https://api.open-meteo.com/v1/forecast")
USER_AGENT = os.getenv("WEATHER_USER_AGENT", "PythonAPIWeatherAssistant/1.0")
REQUEST_TIMEOUT = float(os.getenv("WEATHER_REQUEST_TIMEOUT", "10"))

WMO_WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Foggy",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snow fall",
    73: "Moderate snow fall",
    75: "Heavy snow fall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}

WEATHER_TEMPLATES = {
    "current": (
        "Current weather in {location}{source_note}: {condition}, {temp} "
        "(feels like {feels_like}), humidity {humidity}%, wind {wind} km/h{precip}."
    ),
    "today": (
        "Today's weather in {location}{source_note}: currently {condition}, {temp} "
        "(feels like {feels_like}), humidity {humidity}%, wind {wind} km/h. "
        "Daily range: {temp_min} to {temp_max}{rain_chance}."
    ),
    "tomorrow": (
        "Tomorrow's forecast for {location} ({date}){source_note}: {condition}, "
        "temperature {temp_min} to {temp_max}{rain_chance}{wind}."
    ),
    "forecast_header": (
        "{days}-day weather forecast for {location}{source_note}:"
    ),
    "network_error": (
        "I could not reach the weather service right now. Please try again later."
    ),
    "ip_error": (
        "I could not detect your current location from your IP address. "
        "Please specify a city or location name."
    ),
}

WEATHER_DATA = {
    "openweather_configured": bool(OPENWEATHER_API_KEY),
    "openweather_base_url": OPENWEATHER_BASE_URL,
    "open_meteo_url": OPEN_METEO_URL,
    "wmo_weather_codes": WMO_WEATHER_CODES,
    "templates": WEATHER_TEMPLATES,
}

# Small bounded cache for IP geolocation lookups
_IP_CACHE: dict[str, dict] = {}
_IP_CACHE_MAX = 128


class WeatherError(Exception):
    """Raised when weather or IP-location lookup fails with a user-facing message."""


def _http_get_json(url: str) -> dict | list:
    """Perform an HTTP GET request and return parsed JSON."""
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT) as response:
            return json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
        raise WeatherError(WEATHER_TEMPLATES["network_error"]) from exc


def _is_public_ip(ip_str: str | None) -> bool:
    """Return True if ip_str is a valid, globally routable IP address."""
    if not ip_str:
        return False
    try:
        return ipaddress.ip_address(ip_str.strip()).is_global
    except ValueError:
        return False


def _format_temp(celsius: float) -> str:
    """Format a temperature in Celsius with Fahrenheit equivalent."""
    fahrenheit = (celsius * 9.0 / 5.0) + 32.0
    return f"{celsius:.1f}°C ({fahrenheit:.1f}°F)"


def _format_short_date(iso_date: str) -> str:
    """Format 'YYYY-MM-DD' into a readable label like 'Sun, 20 Dec'."""
    try:
        dt = datetime.strptime(iso_date, "%Y-%m-%d")
        return dt.strftime("%a, %d %b")
    except ValueError:
        return iso_date


def get_ip_location(client_ip: str | None = None) -> dict:
    """Detect approximate location (lat/lon/label) from client or server network IP."""
    target_ip = client_ip.strip() if _is_public_ip(client_ip) else ""
    cache_key = target_ip or "__self__"
    if cache_key in _IP_CACHE:
        return _IP_CACHE[cache_key]

    providers = (
        (
            f"https://ipwho.is/{urllib.parse.quote(target_ip)}"
            if target_ip
            else "https://ipwho.is/",
            "ipwhois",
        ),
        (
            f"https://ipapi.co/{urllib.parse.quote(target_ip)}/json/"
            if target_ip
            else "https://ipapi.co/json/",
            "ipapi",
        ),
    )

    for url, provider in providers:
        try:
            data = _http_get_json(url)
        except WeatherError:
            continue
        if not isinstance(data, dict):
            continue

        if provider == "ipwhois":
            if data.get("success") is False:
                continue
            lat = data.get("latitude")
            lon = data.get("longitude")
            city = (data.get("city") or "").strip()
            region = (data.get("region") or "").strip()
            country = (data.get("country") or "").strip()
            country_code = (data.get("country_code") or "").strip().lower()
        else:
            if data.get("error"):
                continue
            lat = data.get("latitude")
            lon = data.get("longitude")
            city = (data.get("city") or "").strip()
            region = (data.get("region") or "").strip()
            country = (data.get("country_name") or "").strip()
            country_code = (data.get("country_code") or "").strip().lower()

        if lat is None or lon is None:
            continue

        parts = [p for p in (city, region, country) if p]
        label = ", ".join(dict.fromkeys(parts)) if parts else "your current location"
        result = {
            "label": label,
            "country": country,
            "country_code": country_code,
            "lat": float(lat),
            "lon": float(lon),
            "source": "ip",
        }
        if len(_IP_CACHE) >= _IP_CACHE_MAX:
            _IP_CACHE.pop(next(iter(_IP_CACHE)))
        _IP_CACHE[cache_key] = result
        return result

    raise WeatherError(WEATHER_TEMPLATES["ip_error"])


def resolve_weather_location(
    place_name: str | None = None,
    client_ip: str | None = None,
) -> dict:
    """Resolve a named location via OpenStreetMap or fall back to IP/network location."""
    if place_name and place_name.strip():
        try:
            geo = locations.geocode_place(place_name.strip())
        except locations.LocationError as exc:
            raise WeatherError(str(exc)) from exc
        return {
            "label": geo.get("label") or geo.get("name") or place_name.strip(),
            "lat": float(geo["lat"]),
            "lon": float(geo["lon"]),
            "source": "place",
        }
    return get_ip_location(client_ip=client_ip)


def _fetch_openweather(lat: float, lon: float, days: int) -> dict:
    """Fetch current conditions and daily summaries from OpenWeatherMap API."""
    api_key = os.getenv("OPENWEATHER_API_KEY", "").strip() or OPENWEATHER_API_KEY
    common = {"lat": lat, "lon": lon, "appid": api_key, "units": "metric"}

    current_url = (
        f"{OPENWEATHER_BASE_URL.rstrip('/')}/weather?"
        + urllib.parse.urlencode(common)
    )
    forecast_url = (
        f"{OPENWEATHER_BASE_URL.rstrip('/')}/forecast?"
        + urllib.parse.urlencode(common)
    )

    cur = _http_get_json(current_url)
    fc = _http_get_json(forecast_url)
    if not isinstance(cur, dict) or not isinstance(fc, dict):
        raise WeatherError(WEATHER_TEMPLATES["network_error"])

    weather_list = cur.get("weather") or [{}]
    description = (weather_list[0].get("description") or "Clear").capitalize()
    main = cur.get("main") or {}
    wind_ms = float((cur.get("wind") or {}).get("speed") or 0.0)
    rain_1h = float((cur.get("rain") or {}).get("1h") or 0.0)

    current = {
        "condition": description,
        "temp_c": float(main.get("temp", 0.0)),
        "feels_like_c": float(main.get("feels_like", main.get("temp", 0.0))),
        "humidity": int(round(float(main.get("humidity", 0)))),
        "wind_kmh": round(wind_ms * 3.6, 1),
        "precip_mm": rain_1h,
    }

    # Aggregate 3-hour forecast entries into daily summaries
    grouped: dict[str, dict] = {}
    for entry in fc.get("list") or []:
        dt_txt = entry.get("dt_txt", "")
        date_str = dt_txt.split(" ")[0] if dt_txt else ""
        if not date_str:
            continue
        bucket = grouped.setdefault(
            date_str,
            {
                "temps_min": [],
                "temps_max": [],
                "pops": [],
                "winds": [],
                "descriptions": [],
            },
        )
        m = entry.get("main") or {}
        if "temp_min" in m:
            bucket["temps_min"].append(float(m["temp_min"]))
        if "temp_max" in m:
            bucket["temps_max"].append(float(m["temp_max"]))
        bucket["pops"].append(float(entry.get("pop") or 0.0) * 100.0)
        bucket["winds"].append(float((entry.get("wind") or {}).get("speed") or 0.0) * 3.6)
        w = (entry.get("weather") or [{}])[0].get("description")
        if w:
            bucket["descriptions"].append(w.capitalize())

    daily = []
    for date_str in sorted(grouped.keys())[: max(days, 1)]:
        b = grouped[date_str]
        desc = max(set(b["descriptions"]), key=b["descriptions"].count) if b["descriptions"] else "Unknown"
        daily.append(
            {
                "date": date_str,
                "condition": desc,
                "temp_min_c": min(b["temps_min"]) if b["temps_min"] else current["temp_c"],
                "temp_max_c": max(b["temps_max"]) if b["temps_max"] else current["temp_c"],
                "rain_chance": int(round(max(b["pops"]))) if b["pops"] else 0,
                "wind_kmh": round(max(b["winds"]), 1) if b["winds"] else None,
            }
        )

    return {"provider": "OpenWeatherMap", "current": current, "daily": daily}


def _fetch_open_meteo(lat: float, lon: float, days: int) -> dict:
    """Fetch current weather and daily forecast from Open-Meteo (free, no API key)."""
    forecast_days = max(1, min(int(days), 16))
    params = urllib.parse.urlencode(
        {
            "latitude": lat,
            "longitude": lon,
            "current": (
                "temperature_2m,relative_humidity_2m,apparent_temperature,"
                "precipitation,weather_code,wind_speed_10m"
            ),
            "daily": (
                "weather_code,temperature_2m_max,temperature_2m_min,"
                "precipitation_probability_max,wind_speed_10m_max"
            ),
            "timezone": "auto",
            "forecast_days": forecast_days,
        }
    )
    url = f"{OPEN_METEO_URL}?{params}"
    data = _http_get_json(url)
    if not isinstance(data, dict) or "current" not in data:
        raise WeatherError(WEATHER_TEMPLATES["network_error"])

    cur = data["current"]
    code = int(cur.get("weather_code", -1))
    current = {
        "condition": WMO_WEATHER_CODES.get(code, "Unknown conditions"),
        "temp_c": float(cur.get("temperature_2m", 0.0)),
        "feels_like_c": float(cur.get("apparent_temperature", cur.get("temperature_2m", 0.0))),
        "humidity": int(round(float(cur.get("relative_humidity_2m", 0)))),
        "wind_kmh": round(float(cur.get("wind_speed_10m", 0.0)), 1),
        "precip_mm": float(cur.get("precipitation", 0.0)),
    }

    daily_raw = data.get("daily") or {}
    dates = daily_raw.get("time") or []
    codes = daily_raw.get("weather_code") or []
    mins = daily_raw.get("temperature_2m_min") or []
    maxs = daily_raw.get("temperature_2m_max") or []
    probs = daily_raw.get("precipitation_probability_max") or []
    winds = daily_raw.get("wind_speed_10m_max") or []

    daily = []
    for idx, date_str in enumerate(dates):
        d_code = int(codes[idx]) if idx < len(codes) and codes[idx] is not None else -1
        daily.append(
            {
                "date": date_str,
                "condition": WMO_WEATHER_CODES.get(d_code, "Unknown conditions"),
                "temp_min_c": float(mins[idx]) if idx < len(mins) and mins[idx] is not None else current["temp_c"],
                "temp_max_c": float(maxs[idx]) if idx < len(maxs) and maxs[idx] is not None else current["temp_c"],
                "rain_chance": int(round(float(probs[idx]))) if idx < len(probs) and probs[idx] is not None else None,
                "wind_kmh": round(float(winds[idx]), 1) if idx < len(winds) and winds[idx] is not None else None,
            }
        )

    return {"provider": "Open-Meteo", "current": current, "daily": daily}


def fetch_weather(lat: float, lon: float, days: int = 5) -> dict:
    """Fetch weather using OpenWeatherMap when OPENWEATHER_API_KEY is set, else Open-Meteo."""
    api_key = os.getenv("OPENWEATHER_API_KEY", "").strip() or OPENWEATHER_API_KEY
    if api_key:
        try:
            return _fetch_openweather(lat, lon, days=days)
        except WeatherError:
            # Fall back to Open-Meteo if OpenWeatherMap key is invalid or unreachable
            pass
    return _fetch_open_meteo(lat, lon, days=days)


def get_weather_response(
    place_name: str | None = None,
    timeframe: str = "current",
    days: int = 5,
    client_ip: str | None = None,
) -> str:
    """Return a formatted English sentence for current or future weather conditions."""
    needed_days = 2 if timeframe == "tomorrow" else (1 if timeframe in ("current", "today") else max(2, min(int(days), 7)))
    try:
        loc_info = resolve_weather_location(place_name=place_name, client_ip=client_ip)
        weather = fetch_weather(loc_info["lat"], loc_info["lon"], days=needed_days)
    except WeatherError as exc:
        return str(exc)

    source_note = " (from your IP location)" if loc_info["source"] == "ip" else ""
    location_label = loc_info["label"]
    cur = weather["current"]
    daily = weather["daily"]

    if timeframe == "current":
        precip_text = f", precipitation {cur['precip_mm']:.1f} mm" if cur["precip_mm"] > 0 else ""
        return WEATHER_TEMPLATES["current"].format(
            location=location_label,
            source_note=source_note,
            condition=cur["condition"],
            temp=_format_temp(cur["temp_c"]),
            feels_like=_format_temp(cur["feels_like_c"]),
            humidity=cur["humidity"],
            wind=cur["wind_kmh"],
            precip=precip_text,
        )

    if timeframe == "today" and daily:
        today = daily[0]
        rain_text = f", rain chance {today['rain_chance']}%" if today["rain_chance"] is not None else ""
        return WEATHER_TEMPLATES["today"].format(
            location=location_label,
            source_note=source_note,
            condition=cur["condition"],
            temp=_format_temp(cur["temp_c"]),
            feels_like=_format_temp(cur["feels_like_c"]),
            humidity=cur["humidity"],
            wind=cur["wind_kmh"],
            temp_min=_format_temp(today["temp_min_c"]),
            temp_max=_format_temp(today["temp_max_c"]),
            rain_chance=rain_text,
        )

    if timeframe == "tomorrow":
        tomorrow_iso = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        target = next((d for d in daily if d["date"] == tomorrow_iso), None)
        if target is None:
            target = daily[1] if len(daily) > 1 else (daily[0] if daily else None)
        if target is not None:
            rain_text = (
                f", rain chance {target['rain_chance']}%"
                if target["rain_chance"] is not None
                else ""
            )
            wind_text = (
                f", max wind {target['wind_kmh']} km/h"
                if target["wind_kmh"] is not None
                else ""
            )
            return WEATHER_TEMPLATES["tomorrow"].format(
                location=location_label,
                date=_format_short_date(target["date"]),
                source_note=source_note,
                condition=target["condition"],
                temp_min=_format_temp(target["temp_min_c"]),
                temp_max=_format_temp(target["temp_max_c"]),
                rain_chance=rain_text,
                wind=wind_text,
            )

    if not daily:
        return WEATHER_TEMPLATES["network_error"]

    shown = daily[:needed_days]
    header = WEATHER_TEMPLATES["forecast_header"].format(
        days=len(shown),
        location=location_label,
        source_note=source_note,
    )
    entries = []
    for day in shown:
        rain_part = (
            f", rain chance {day['rain_chance']}%"
            if day["rain_chance"] is not None
            else ""
        )
        entries.append(
            f"{_format_short_date(day['date'])}: {day['condition']}, "
            f"{day['temp_min_c']:.1f}°C to {day['temp_max_c']:.1f}°C{rain_part}"
        )
    return f"{header} " + "; ".join(entries) + "."


def get_current_weather_response(
    place_name: str | None = None,
    client_ip: str | None = None,
) -> str:
    """Convenience wrapper returning present weather conditions."""
    return get_weather_response(place_name=place_name, timeframe="current", client_ip=client_ip)


def get_forecast_response(
    place_name: str | None = None,
    days: int = 5,
    client_ip: str | None = None,
) -> str:
    """Convenience wrapper returning upcoming weather forecast."""
    return get_weather_response(
        place_name=place_name, timeframe="forecast", days=days, client_ip=client_ip
    )
