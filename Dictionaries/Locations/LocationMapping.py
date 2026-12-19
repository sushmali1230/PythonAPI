"""OpenStreetMap (Nominatim + OSRM) lookup for distance, best routes, and directions."""

import json
import math
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

NOMINATIM_URL = os.getenv("NOMINATIM_URL", "https://nominatim.openstreetmap.org/search")
OSRM_BASE_URL = os.getenv("OSRM_BASE_URL", "https://router.project-osrm.org/route/v1")
USER_AGENT = os.getenv("OSM_USER_AGENT", "PythonAPILocationAssistant/1.0")
REQUEST_TIMEOUT = float(os.getenv("OSM_REQUEST_TIMEOUT", "10"))
NOMINATIM_MIN_INTERVAL = 1.0  # Respect Nominatim's 1 request/sec policy

PROFILES = {
    "driving": "driving",
    "drive": "driving",
    "car": "driving",
    "walking": "foot",
    "walk": "foot",
    "foot": "foot",
    "cycling": "bike",
    "cycle": "bike",
    "bike": "bike",
    "bicycle": "bike",
}

PROFILE_LABELS = {
    "driving": "driving",
    "foot": "walking",
    "bike": "cycling",
}

# Maps trailing qualifier words to preferred Nominatim addresstypes
QUALIFIER_TYPES = {
    "city": {"city", "town", "municipality"},
    "town": {"town", "city", "village", "municipality"},
    "village": {"village", "hamlet", "town"},
    "district": {"state_district", "county", "district", "city_district"},
    "subdistrict": {"subdistrict", "county"},
    "state": {"state", "province"},
    "country": {"country"},
}

# Prefer settlements/administrative places over random buildings/hospitals/roads
PLACE_TYPE_PRIORITY = {
    "city": 100,
    "town": 95,
    "municipality": 92,
    "village": 88,
    "state_district": 80,
    "county": 78,
    "suburb": 72,
    "district": 70,
    "city_district": 68,
    "state": 65,
    "province": 65,
    "country": 60,
    "hamlet": 55,
    "neighbourhood": 35,
}

LOCATION_TEMPLATES = {
    "distance": (
        "The {mode} distance from {origin} to {destination} is {distance}{via} "
        "(estimated time: {duration}; straight-line distance: {straight_line})."
    ),
    "distance_fallback": (
        "I could not fetch road routing right now, so here is the straight-line "
        "distance from {origin} to {destination}: {straight_line}."
    ),
    "best_route": (
        "The best {mode} route from {origin} to {destination} is {distance} "
        "and takes about {duration}{via}."
    ),
    "directions_header": (
        "Directions ({mode}) from {origin} to {destination} ({distance}, about {duration}):"
    ),
    "coordinates": "'{name}' is located at latitude {lat:.5f}, longitude {lon:.5f}.",
    "place_not_found": "I could not find the location '{place}' on OpenStreetMap.",
    "network_error": (
        "I could not reach the OpenStreetMap service right now. Please try again later."
    ),
    "no_route": "I could not find a {mode} route from {origin} to {destination}.",
}

LOCATION_DATA = {
    "nominatim_url": NOMINATIM_URL,
    "osrm_base_url": OSRM_BASE_URL,
    "profiles": PROFILES,
    "profile_labels": PROFILE_LABELS,
    "templates": LOCATION_TEMPLATES,
}

# Small in-memory cache so repeated queries do not hammer Nominatim
_GEOCODE_CACHE: dict[str, dict] = {}
_GEOCODE_CACHE_MAX = 256
_last_nominatim_call: float = 0.0


class LocationError(Exception):
    """Raised when geocoding or routing fails with a user-facing message."""


def normalize_profile(mode: str | None) -> str:
    """Normalize a travel mode label to an OSRM routing profile."""
    if not mode:
        return "driving"
    return PROFILES.get(mode.strip().lower(), "driving")


def haversine_distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Compute great-circle distance in kilometers between two coordinates."""
    earth_radius_km = 6371.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(d_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return earth_radius_km * c


def format_distance(meters: float) -> str:
    """Format meters cleanly into meters or kilometers + miles."""
    if meters < 1000:
        return f"{round(meters)} m"
    km = meters / 1000.0
    miles = km * 0.621371
    return f"{km:.1f} km ({miles:.1f} mi)"


def format_duration(seconds: float) -> str:
    """Format seconds into a readable duration string."""
    total_minutes = int(round(seconds / 60))
    if total_minutes < 1:
        return "< 1 min"
    hours, minutes = divmod(total_minutes, 60)
    if hours == 0:
        return f"{minutes} min"
    if minutes == 0:
        return f"{hours} hr"
    return f"{hours} hr {minutes} min"


def _http_get_json(url: str) -> dict | list:
    """Perform an HTTP GET request with a descriptive User-Agent and return parsed JSON."""
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT) as response:
            raw_body = response.read().decode("utf-8")
            return json.loads(raw_body)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
        raise LocationError(LOCATION_TEMPLATES["network_error"]) from exc


def _nominatim_search(query_text: str, limit: int = 5) -> list[dict]:
    """Query Nominatim search with polite rate spacing."""
    global _last_nominatim_call
    elapsed = time.monotonic() - _last_nominatim_call
    if _last_nominatim_call and elapsed < NOMINATIM_MIN_INTERVAL:
        time.sleep(NOMINATIM_MIN_INTERVAL - elapsed)

    query = urllib.parse.urlencode(
        {"q": query_text, "format": "jsonv2", "limit": limit, "addressdetails": 1}
    )
    url = f"{NOMINATIM_URL}?{query}"
    data = _http_get_json(url)
    _last_nominatim_call = time.monotonic()
    return data if isinstance(data, list) else []


def _split_qualifier(place_name: str) -> tuple[str, str | None]:
    """Split a trailing qualifier such as 'city' or 'district' from a place name."""
    match = re.fullmatch(
        r"(.+?)\s+(city|town|village|district|subdistrict|state|country)",
        place_name.strip(),
        flags=re.IGNORECASE,
    )
    if match:
        return match.group(1).strip(), match.group(2).lower()
    return place_name.strip(), None


def _score_candidate(item: dict, preferred_types: set[str] | None, target_name: str) -> tuple:
    """Rank Nominatim candidates so real cities/places beat POIs, roads, or buildings."""
    addr_type = (item.get("addresstype") or item.get("type") or "").lower()
    category = (item.get("category") or "").lower()
    importance = float(item.get("importance") or 0.0)
    short_name = (item.get("name") or "").strip().lower()

    # Big boost when the candidate matches an explicitly requested qualifier (e.g. "city")
    qualifier_match = 1 if (preferred_types and addr_type in preferred_types) else 0

    # Prefer administrative boundaries and place nodes over hospitals, buildings, roads
    is_place_or_boundary = 1 if category in ("boundary", "place") else 0
    type_priority = PLACE_TYPE_PRIORITY.get(addr_type, 10 if is_place_or_boundary else 0)
    exact_name_match = 1 if short_name == target_name.strip().lower() else 0

    return (
        qualifier_match,
        is_place_or_boundary,
        exact_name_match,
        round(importance, 3),
        type_priority,
    )


def _select_best_candidate(
    candidates: list[dict],
    preferred_types: set[str] | None,
    target_name: str,
) -> dict | None:
    """Pick the highest-ranked valid Nominatim candidate."""
    if not candidates:
        return None
    ranked = sorted(
        candidates,
        key=lambda item: _score_candidate(item, preferred_types, target_name),
        reverse=True,
    )
    return ranked[0]


def _build_place_record(item: dict, fallback_name: str) -> dict:
    """Normalize a Nominatim result dict into our internal place record."""
    address = item.get("address") or {}
    short_name = (item.get("name") or "").strip()
    display_name = item.get("display_name") or fallback_name
    region = (
        address.get("state")
        or address.get("province")
        or address.get("region")
        or address.get("country")
        or ""
    ).strip()

    if short_name and region and region.lower() != short_name.lower():
        label = f"{short_name}, {region}"
    elif short_name:
        label = short_name
    else:
        parts = [p.strip() for p in display_name.split(",") if p.strip()]
        label = ", ".join(parts[:2]) if len(parts) >= 2 else (parts[0] if parts else fallback_name)

    return {
        "name": display_name,
        "short_name": short_name or fallback_name,
        "label": label,
        "addresstype": (item.get("addresstype") or item.get("type") or "").lower(),
        "category": (item.get("category") or "").lower(),
        "lat": float(item["lat"]),
        "lon": float(item["lon"]),
    }


def _cache_place(key: str, record: dict) -> None:
    """Store a geocoded record in the bounded in-memory cache."""
    if len(_GEOCODE_CACHE) >= _GEOCODE_CACHE_MAX:
        _GEOCODE_CACHE.pop(next(iter(_GEOCODE_CACHE)))
    _GEOCODE_CACHE[key] = record


def geocode_place(place_name: str) -> dict:
    """Resolve a place name to latitude/longitude using OpenStreetMap Nominatim."""
    cleaned = place_name.strip()
    if not cleaned:
        raise LocationError("Please provide a valid location name.")

    cache_key = cleaned.lower()
    if cache_key in _GEOCODE_CACHE:
        return _GEOCODE_CACHE[cache_key]

    base_name, qualifier = _split_qualifier(cleaned)
    preferred_types = QUALIFIER_TYPES.get(qualifier) if qualifier else None

    # 1. Try the raw query first (handles real names like "New York City", "Mexico City")
    raw_candidates = _nominatim_search(cleaned, limit=5)
    best_raw = _select_best_candidate(raw_candidates, preferred_types, cleaned)

    # 2. If user added a qualifier like "Thane city" or "panvel city", Nominatim often
    #    matches unrelated POIs/neighbourhoods. Retry with the base name and prefer that type.
    best = best_raw
    used_base_fallback = False
    if qualifier and preferred_types:
        raw_is_good_match = (
            best_raw is not None
            and best_raw.get("category") in ("boundary", "place")
            and (best_raw.get("addresstype") or "").lower() in preferred_types
        )
        if not raw_is_good_match:
            base_candidates = _nominatim_search(base_name, limit=5)
            best_base = _select_best_candidate(base_candidates, preferred_types, base_name)
            if best_base is not None:
                best = best_base
                used_base_fallback = True

    if best is None:
        raise LocationError(LOCATION_TEMPLATES["place_not_found"].format(place=cleaned))

    try:
        result = _build_place_record(best, base_name if used_base_fallback else cleaned)
    except (KeyError, ValueError, TypeError) as exc:
        raise LocationError(LOCATION_TEMPLATES["place_not_found"].format(place=cleaned)) from exc

    _cache_place(cache_key, result)
    if used_base_fallback:
        _cache_place(base_name.lower(), result)
    return result


def format_step_instruction(step: dict) -> str:
    """Convert an OSRM step maneuver dict into a clear English instruction."""
    maneuver = step.get("maneuver", {})
    m_type = maneuver.get("type", "continue")
    modifier = maneuver.get("modifier", "")
    road = (step.get("name") or "").strip()
    distance = float(step.get("distance", 0))
    dist_text = f" ({format_distance(distance)})" if distance >= 10 else ""

    road_suffix = f" onto {road}" if road else ""
    if m_type == "depart":
        base = f"Depart heading {modifier}" if modifier else "Depart"
        return f"{base}{f' on {road}' if road else ''}{dist_text}."
    if m_type == "arrive":
        return "Arrive at your destination."
    if m_type in ("roundabout", "rotary"):
        exit_num = maneuver.get("exit")
        exit_text = f" and take exit {exit_num}" if exit_num else ""
        return f"Enter the roundabout{exit_text}{road_suffix}{dist_text}."
    if m_type == "turn":
        direction = f" {modifier}" if modifier else ""
        return f"Turn{direction}{road_suffix}{dist_text}."
    if m_type == "new name":
        return f"Continue{road_suffix}{dist_text}."
    if m_type == "merge":
        return f"Merge{f' {modifier}' if modifier else ''}{road_suffix}{dist_text}."
    if m_type == "fork":
        return f"Keep {modifier or 'straight'} at the fork{road_suffix}{dist_text}."
    if m_type == "off ramp":
        return f"Take the exit ramp{f' {modifier}' if modifier else ''}{road_suffix}{dist_text}."
    if m_type == "on ramp":
        return f"Take the ramp{f' {modifier}' if modifier else ''}{road_suffix}{dist_text}."
    if m_type == "end of road":
        return f"At the end of the road, turn {modifier or 'ahead'}{road_suffix}{dist_text}."

    action = m_type.replace("_", " ").capitalize()
    mod_text = f" {modifier}" if modifier else ""
    return f"{action}{mod_text}{road_suffix}{dist_text}."


def _summarize_label(place: dict, fallback: str) -> str:
    """Return a concise human-readable label for a geocoded place."""
    if place.get("label"):
        return place["label"]
    parts = [p.strip() for p in place.get("name", "").split(",") if p.strip()]
    if len(parts) >= 2:
        return f"{parts[0]}, {parts[1]}"
    if parts:
        return parts[0]
    return fallback


def _extract_route_summary(legs: list[dict]) -> str:
    """Return OSRM's leg summary, or infer top road names from steps if blank."""
    summaries = [leg.get("summary", "").strip() for leg in legs if (leg.get("summary") or "").strip()]
    if summaries:
        return ", ".join(summaries)

    ranked_steps: list[dict] = []
    for leg in legs:
        ranked_steps.extend(leg.get("steps", []))
    ranked_steps.sort(key=lambda s: float(s.get("distance", 0)), reverse=True)

    roads: list[str] = []
    for step in ranked_steps:
        name = (step.get("name") or "").strip()
        if name and name not in roads:
            roads.append(name)
        if len(roads) == 2:
            break
    return ", ".join(roads)


def get_routes(
    origin: str,
    destination: str,
    mode: str = "driving",
    include_steps: bool = True,
    alternatives: bool = True,
) -> dict:
    """Geocode origin/destination and query OSRM (OpenStreetMap data) for routes."""
    profile = normalize_profile(mode)
    origin_geo = geocode_place(origin)
    dest_geo = geocode_place(destination)

    straight_line_km = haversine_distance_km(
        origin_geo["lat"], origin_geo["lon"], dest_geo["lat"], dest_geo["lon"]
    )

    coords = (
        f"{origin_geo['lon']},{origin_geo['lat']};"
        f"{dest_geo['lon']},{dest_geo['lat']}"
    )
    params = urllib.parse.urlencode(
        {
            "overview": "false",
            "alternatives": "true" if alternatives else "false",
            "steps": "true" if include_steps else "false",
        }
    )
    url = f"{OSRM_BASE_URL.rstrip('/')}/{profile}/{coords}?{params}"

    payload = {
        "origin": origin_geo,
        "destination": dest_geo,
        "profile": profile,
        "mode_label": PROFILE_LABELS[profile],
        "straight_line_km": straight_line_km,
        "routes": [],
        "routing_error": None,
    }

    try:
        data = _http_get_json(url)
    except LocationError as exc:
        payload["routing_error"] = str(exc)
        return payload

    if not isinstance(data, dict) or data.get("code") != "Ok" or not data.get("routes"):
        payload["routing_error"] = LOCATION_TEMPLATES["no_route"].format(
            mode=PROFILE_LABELS[profile],
            origin=_summarize_label(origin_geo, origin),
            destination=_summarize_label(dest_geo, destination),
        )
        return payload

    parsed_routes: list[dict] = []
    for route in data["routes"]:
        legs = route.get("legs") or []
        summary = _extract_route_summary(legs)
        steps: list[str] = []
        if include_steps:
            for leg in legs:
                for step in leg.get("steps", []):
                    steps.append(format_step_instruction(step))

        parsed_routes.append(
            {
                "distance_m": float(route.get("distance", 0)),
                "duration_s": float(route.get("duration", 0)),
                "summary": summary,
                "steps": steps,
            }
        )

    payload["routes"] = parsed_routes
    return payload


def get_distance_response(origin: str, destination: str, mode: str = "driving") -> str:
    """Return a sentence describing the distance, best route road summary, and time."""
    try:
        # Request steps=True so OSRM populates the road summary (e.g. "NH48, Mumbra-Kausa Bypass")
        data = get_routes(origin, destination, mode=mode, include_steps=True, alternatives=False)
    except LocationError as exc:
        return str(exc)

    origin_label = _summarize_label(data["origin"], origin)
    dest_label = _summarize_label(data["destination"], destination)
    straight_text = format_distance(data["straight_line_km"] * 1000)

    if not data["routes"]:
        return LOCATION_TEMPLATES["distance_fallback"].format(
            origin=origin_label,
            destination=dest_label,
            straight_line=straight_text,
        )

    best = data["routes"][0]
    via_text = f" via {best['summary']}" if best["summary"] else ""
    return LOCATION_TEMPLATES["distance"].format(
        mode=data["mode_label"],
        origin=origin_label,
        destination=dest_label,
        distance=format_distance(best["distance_m"]),
        via=via_text,
        duration=format_duration(best["duration_s"]),
        straight_line=straight_text,
    )


def get_best_route_response(origin: str, destination: str, mode: str = "driving") -> str:
    """Return a sentence describing the best route and any alternatives."""
    try:
        # Request steps=True so OSRM populates the road summary for best/alternative routes
        data = get_routes(origin, destination, mode=mode, include_steps=True, alternatives=True)
    except LocationError as exc:
        return str(exc)

    if not data["routes"]:
        return data["routing_error"] or LOCATION_TEMPLATES["network_error"]

    origin_label = _summarize_label(data["origin"], origin)
    dest_label = _summarize_label(data["destination"], destination)
    best = data["routes"][0]
    via_text = f" via {best['summary']}" if best["summary"] else ""

    sentence = LOCATION_TEMPLATES["best_route"].format(
        mode=data["mode_label"],
        origin=origin_label,
        destination=dest_label,
        distance=format_distance(best["distance_m"]),
        duration=format_duration(best["duration_s"]),
        via=via_text,
    )

    if len(data["routes"]) > 1:
        alt_descriptions = []
        for idx, alt in enumerate(data["routes"][1:3], start=1):
            alt_via = f" via {alt['summary']}" if alt["summary"] else ""
            alt_descriptions.append(
                f"Option {idx + 1}: {format_distance(alt['distance_m'])}, "
                f"{format_duration(alt['duration_s'])}{alt_via}"
            )
        sentence += " Alternative route(s): " + "; ".join(alt_descriptions) + "."

    return sentence


def get_directions_response(
    origin: str,
    destination: str,
    mode: str = "driving",
    max_steps: int = 12,
) -> str:
    """Return turn-by-turn directions from origin to destination."""
    try:
        data = get_routes(origin, destination, mode=mode, include_steps=True, alternatives=False)
    except LocationError as exc:
        return str(exc)

    if not data["routes"]:
        return data["routing_error"] or LOCATION_TEMPLATES["network_error"]

    origin_label = _summarize_label(data["origin"], origin)
    dest_label = _summarize_label(data["destination"], destination)
    best = data["routes"][0]
    header = LOCATION_TEMPLATES["directions_header"].format(
        mode=data["mode_label"],
        origin=origin_label,
        destination=dest_label,
        distance=format_distance(best["distance_m"]),
        duration=format_duration(best["duration_s"]),
    )

    steps = best["steps"]
    if not steps:
        via_text = f" via {best['summary']}" if best["summary"] else ""
        return f"{header} Head toward {dest_label}{via_text}."

    shown = steps[:max_steps]
    formatted_steps = " ".join(
        f"{idx}. {step}" for idx, step in enumerate(shown, start=1)
    )
    remaining = len(steps) - len(shown)
    extra = f" (...and {remaining} more step(s).)" if remaining > 0 else ""
    return f"{header} {formatted_steps}{extra}"


def get_location_coordinates_response(place_name: str) -> str:
    """Return the latitude and longitude of a place from OpenStreetMap Nominatim."""
    try:
        place = geocode_place(place_name)
    except LocationError as exc:
        return str(exc)

    return LOCATION_TEMPLATES["coordinates"].format(
        name=place["name"],
        lat=place["lat"],
        lon=place["lon"],
    )
