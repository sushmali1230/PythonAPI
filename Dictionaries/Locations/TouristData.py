"""Tourist data lookup (attractions, hotels, restaurants, routes) via OpenStreetMap Overpass API."""

import json
import os
import urllib.error
import urllib.parse
import urllib.request

from Dictionaries.Locations import LocationMapping as locations
from Dictionaries.Weather import WeatherData as weather

OVERPASS_URL = os.getenv("OVERPASS_URL", "").strip()
OVERPASS_URLS = (
    [OVERPASS_URL]
    if OVERPASS_URL
    else [
        "https://overpass.openstreetmap.fr/api/interpreter",
        "https://overpass-api.de/api/interpreter",
    ]
)
USER_AGENT = os.getenv("OSM_USER_AGENT", "PythonAPITouristAssistant/1.0")
REQUEST_TIMEOUT = float(os.getenv("OVERPASS_TIMEOUT", "15"))
DEFAULT_RADIUS_M = int(os.getenv("OVERPASS_RADIUS_M", "7000"))

CATEGORY_FILTERS = {
    "attractions": [
        ('nwr["tourism"~"^(attraction|museum|viewpoint|theme_park|zoo|gallery|aquarium)$"]', True),
        ('nwr["historic"~"^(monument|castle|fort|ruins|memorial|archaeological_site)$"]', True),
    ],
    "hotels": [
        ('nwr["tourism"~"^(hotel|resort|guest_house|hostel|motel)$"]', True),
    ],
    "restaurants": [
        ('nwr["amenity"~"^(restaurant|cafe|food_court|fast_food)$"]', True),
    ],
    "routes": [
        ('relation["type"="route"]["route"~"^(hiking|bicycle|foot|mtb|horse|tourist)$"]', False),
        ('nwr["tourism"="trailhead"]', True),
    ],
}

CATEGORY_LABELS = {
    "attractions": "tourist attractions",
    "hotels": "hotels & stays",
    "restaurants": "restaurants & cafes",
    "routes": "tourist & scenic routes",
}

TOURIST_TEMPLATES = {
    "results_header": "Top {category_label} in {location}{source_note}:",
    "overview_header": "Tourism guide for {location}{source_note}:",
    "no_results": "I could not find any {category_label} near {location} on OpenStreetMap.",
    "network_error": (
        "I could not reach the OpenStreetMap Overpass API right now. Please try again later."
    ),
}

TOURIST_DATA = {
    "overpass_urls": OVERPASS_URLS,
    "default_radius_m": DEFAULT_RADIUS_M,
    "categories": list(CATEGORY_FILTERS.keys()),
    "category_labels": CATEGORY_LABELS,
    "templates": TOURIST_TEMPLATES,
}

# Small bounded cache to avoid repeated Overpass queries for the same area & category
_OVERPASS_CACHE: dict[tuple[str, float, float, int], list[dict]] = {}
_OVERPASS_CACHE_MAX = 128


class TouristError(Exception):
    """Raised when Overpass or location lookup fails with a user-facing message."""


def _post_overpass(query: str) -> dict:
    """Send an Overpass QL query via HTTP POST with mirror fallback and return JSON."""
    body = urllib.parse.urlencode({"data": query}).encode("utf-8")
    for endpoint in OVERPASS_URLS:
        request = urllib.request.Request(
            endpoint,
            data=body,
            method="POST",
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "application/json",
                "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT) as response:
                data = json.loads(response.read().decode("utf-8"))
                if isinstance(data, dict) and "elements" in data:
                    return data
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
            continue
    raise TouristError(TOURIST_TEMPLATES["network_error"])


def build_overpass_query(
    lat: float,
    lon: float,
    category: str,
    radius_m: int = DEFAULT_RADIUS_M,
    limit: int = 40,
) -> str:
    """Construct an Overpass QL query around (lat, lon) for a given tourist category."""
    filters = CATEGORY_FILTERS.get(category)
    if not filters:
        raise TouristError(f"Unsupported tourism category: '{category}'.")

    lines = [f"[out:json][timeout:{int(REQUEST_TIMEOUT)}];", "("]
    for selector, _ in filters:
        lines.append(f"  {selector}(around:{radius_m},{lat:.6f},{lon:.6f});")
    lines.append(");")
    lines.append(f"out center {limit};")
    return "\n".join(lines)


def _extract_coords(element: dict) -> tuple[float | None, float | None]:
    """Extract (lat, lon) from a node, way/relation center, or bounds."""
    if "lat" in element and "lon" in element:
        return float(element["lat"]), float(element["lon"])
    center = element.get("center")
    if isinstance(center, dict) and "lat" in center and "lon" in center:
        return float(center["lat"]), float(center["lon"])
    return None, None


def _describe_element(element: dict, category: str, origin_lat: float, origin_lon: float) -> dict | None:
    """Normalize an Overpass element into a clean, readable record."""
    tags = element.get("tags") or {}
    name = (tags.get("name") or tags.get("name:en") or "").strip()
    if not name:
        return None

    lat, lon = _extract_coords(element)
    dist_km = (
        locations.haversine_distance_km(origin_lat, origin_lon, lat, lon)
        if lat is not None and lon is not None
        else None
    )

    details: list[str] = []
    if category == "attractions":
        kind = tags.get("tourism") or tags.get("historic") or ""
        if kind:
            details.append(kind.replace("_", " "))
    elif category == "hotels":
        kind = tags.get("tourism") or "hotel"
        stars = tags.get("stars")
        label = f"{stars}-star {kind.replace('_', ' ')}" if stars else kind.replace("_", " ")
        details.append(label)
    elif category == "restaurants":
        kind = tags.get("amenity") or "restaurant"
        details.append(kind.replace("_", " "))
        cuisine = tags.get("cuisine")
        if cuisine:
            details.append(f"cuisine: {cuisine.replace(';', ', ').replace('_', ' ')}")
    elif category == "routes":
        r_type = tags.get("route") or "route"
        details.append(f"{r_type.replace('_', ' ')} route")
        route_dist = tags.get("distance")
        if route_dist:
            details.append(f"length {route_dist}")

    if dist_km is not None:
        details.append(locations.format_distance(dist_km * 1000))

    return {
        "name": name,
        "details": ", ".join(details),
        "distance_km": dist_km if dist_km is not None else 9999.0,
        "lat": lat,
        "lon": lon,
    }


def fetch_tourist_places(
    lat: float,
    lon: float,
    category: str,
    radius_m: int = DEFAULT_RADIUS_M,
    limit: int = 8,
) -> list[dict]:
    """Query Overpass API and return deduplicated, distance-sorted places."""
    cache_key = (category, round(lat, 3), round(lon, 3), radius_m)
    if cache_key in _OVERPASS_CACHE:
        return _OVERPASS_CACHE[cache_key][:limit]

    query = build_overpass_query(lat, lon, category=category, radius_m=radius_m)
    data = _post_overpass(query)
    elements = data.get("elements") if isinstance(data, dict) else None
    if not isinstance(elements, list):
        return []

    seen: set[str] = set()
    results: list[dict] = []
    for el in elements:
        item = _describe_element(el, category, lat, lon)
        if not item:
            continue
        key = item["name"].lower()
        if key in seen:
            continue
        seen.add(key)
        results.append(item)

    results.sort(key=lambda r: r["distance_km"])

    if len(_OVERPASS_CACHE) >= _OVERPASS_CACHE_MAX:
        _OVERPASS_CACHE.pop(next(iter(_OVERPASS_CACHE)))
    _OVERPASS_CACHE[cache_key] = results
    return results[:limit]


def _resolve_target_location(
    place_name: str | None = None,
    client_ip: str | None = None,
) -> dict:
    """Resolve a place via OpenStreetMap Nominatim, or fall back to IP location."""
    try:
        return weather.resolve_weather_location(place_name=place_name, client_ip=client_ip)
    except weather.WeatherError as exc:
        raise TouristError(str(exc)) from exc


def _format_items(items: list[dict]) -> str:
    """Format a list of tourist place records into a numbered inline string."""
    parts = []
    for idx, item in enumerate(items, start=1):
        suffix = f" ({item['details']})" if item["details"] else ""
        parts.append(f"{idx}. {item['name']}{suffix}")
    return "; ".join(parts)


def get_tourist_category_response(
    category: str,
    place_name: str | None = None,
    limit: int = 6,
    client_ip: str | None = None,
) -> str:
    """Return attractions, hotels, restaurants, or tourist routes for a location."""
    try:
        loc_info = _resolve_target_location(place_name=place_name, client_ip=client_ip)
        radius = 15000 if category == "routes" else DEFAULT_RADIUS_M
        items = fetch_tourist_places(
            loc_info["lat"],
            loc_info["lon"],
            category=category,
            radius_m=radius,
            limit=limit,
        )
    except TouristError as exc:
        return str(exc)

    source_note = " (from your IP location)" if loc_info["source"] == "ip" else ""
    label = CATEGORY_LABELS[category]
    if not items:
        return TOURIST_TEMPLATES["no_results"].format(
            category_label=label,
            location=loc_info["label"],
        )

    header = TOURIST_TEMPLATES["results_header"].format(
        category_label=label,
        location=loc_info["label"],
        source_note=source_note,
    )
    return f"{header} {_format_items(items)}."


def get_tourism_overview_response(
    place_name: str | None = None,
    client_ip: str | None = None,
) -> str:
    """Return a combined tourism overview (attractions, hotels, restaurants, routes)."""
    try:
        loc_info = _resolve_target_location(place_name=place_name, client_ip=client_ip)
        lat, lon = loc_info["lat"], loc_info["lon"]

        # Single combined Overpass query for overview to be fast and polite
        query = f"""[out:json][timeout:{int(REQUEST_TIMEOUT)}];
(
  nwr["tourism"~"^(attraction|museum|viewpoint|theme_park|zoo|gallery)$"](around:{DEFAULT_RADIUS_M},{lat:.6f},{lon:.6f});
  nwr["historic"~"^(monument|castle|fort|ruins|memorial)$"](around:{DEFAULT_RADIUS_M},{lat:.6f},{lon:.6f});
  nwr["tourism"~"^(hotel|resort|guest_house|hostel)$"](around:{DEFAULT_RADIUS_M},{lat:.6f},{lon:.6f});
  nwr["amenity"~"^(restaurant|cafe)$"](around:{DEFAULT_RADIUS_M},{lat:.6f},{lon:.6f});
  relation["type"="route"]["route"~"^(hiking|bicycle|foot|tourist)$"](around:15000,{lat:.6f},{lon:.6f});
);
out center 60;"""
        data = _post_overpass(query)
    except TouristError as exc:
        return str(exc)

    elements = data.get("elements") if isinstance(data, dict) else []
    buckets: dict[str, list[dict]] = {
        "attractions": [],
        "hotels": [],
        "restaurants": [],
        "routes": [],
    }
    seen: dict[str, set[str]] = {k: set() for k in buckets}

    for el in elements or []:
        tags = el.get("tags") or {}
        cat: str | None = None
        if tags.get("type") == "route" or tags.get("route"):
            cat = "routes"
        elif tags.get("tourism") in ("hotel", "resort", "guest_house", "hostel", "motel"):
            cat = "hotels"
        elif tags.get("amenity") in ("restaurant", "cafe", "food_court", "fast_food"):
            cat = "restaurants"
        elif tags.get("tourism") or tags.get("historic"):
            cat = "attractions"

        if not cat:
            continue
        item = _describe_element(el, cat, lat, lon)
        if not item:
            continue
        key = item["name"].lower()
        if key in seen[cat]:
            continue
        seen[cat].add(key)
        buckets[cat].append(item)

    sections: list[str] = []
    for cat in ("attractions", "hotels", "restaurants", "routes"):
        if buckets[cat]:
            buckets[cat].sort(key=lambda r: r["distance_km"])
            top_names = ", ".join(item["name"] for item in buckets[cat][:3])
            sections.append(f"{CATEGORY_LABELS[cat].capitalize()}: {top_names}")

    if not sections:
        return f"I could not find tourist listings near {loc_info['label']} on OpenStreetMap."

    source_note = " (from your IP location)" if loc_info["source"] == "ip" else ""
    header = TOURIST_TEMPLATES["overview_header"].format(
        location=loc_info["label"],
        source_note=source_note,
    )
    return f"{header} " + "; ".join(sections) + "."
