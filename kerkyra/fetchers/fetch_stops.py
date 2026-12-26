from pathlib import Path
import sys

COMMON_DIR = Path(__file__).resolve().parents[2] / "common"
if str(COMMON_DIR) not in sys.path:
    sys.path.insert(0, str(COMMON_DIR))


from concurrent.futures import ThreadPoolExecutor
import re
import json
from bs4 import BeautifulSoup

from models.stop import Stop
from models.trip import Trip
from mhtml import get_text
from threaded import get_workers

# This is a dictionary of things we already know and should not change
# If any change happens to any of these, we must change it manually
pre_known = {
    "stop_desc": "",
    "wheelchair_boarding": "0",
}


def _fetch_stops_for_trip(href: str) -> set[Stop]:
    """
    Visits a trip url and gathers all of its stops.

    Args:
        href (str): The url of the trip to scrape stops from

    Returns:
        set[Stop]: A set of stops.
    """
    stops = set()

    text = get_text(href)
    if text is None:
        return []

    soup = BeautifulSoup(text, 'lxml')

    # Find the script that contains the stop data
    script = None
    for s in soup.find_all("script"):
        sstr = s.string
        stxt = s.get_text()
        orify = sstr or stxt
        if "const allStops =" in orify:
            script = orify

    if script is None:
        print("ERROR: Failed to find script with stops which included const \"allStops =\" in it")
        return []

    try:
        # The () around \[\{.*?\}\s*,\s*\] allow for the actual array to be in group(1)
        stops_match = re.search(r"const allStops\s*=\s*(\[\{.*?\}\s*,\s*\]);", script, re.S)
        stops_raw = stops_match.group(1)
        stops_raw = re.sub(r",\s*\]", "]", stops_raw)

        # Encapsulate keys in "" so that json can read them (id: "someid" -> "id": "someid") 
        stops_json = re.sub(r"([{,]\s*)([A-Za-z_][A-Za-z0-9_]*)\s*:", r'\1"\2":', stops_raw)

        # Escape stray backslashes so json.loads() doesn't choke on them
        stops_json = stops_json.replace("\\'", "'")
        stops_json = re.sub(r'\\(?!["\\/bfnrtu])', r"\\\\", stops_json)
        
        stops_json = json.loads(stops_json)

        # Cached polyline segments (already valid JSON) - use for shapes possibly
        # route_match = re.search(r"const cachedRouteData\s*=\s*(\{.*?\});", script, re.S)
        # route_data = json.loads(route_match.group(1)) if route_match else None

        for sjson in stops_json:
            s = Stop(**pre_known)
            s.stop_id = sjson["stopId"]
            s.stop_name = sjson["name"]
            s.stop_lat = sjson["lat"]
            s.stop_lon = sjson["lng"]

            stops.update(s.value_if_valid())
    except Exception as e:
        print("ERROR: Could not find stops for trip with href = ", href, e)

    return stops


def fetch_stops(trips: list[Trip]) -> list[Stop]:
    """
    Finds all stops for all different trips
    
    Args:
        trips (list[Trip]): The list of trips fetched. This is needed to acquire all possible trips which cannot be found using a plain fetch_route_info() call.

    Returns:
        list[Stop]: A list of all stops for every trip
    """

    stops = set()
    futures = []

    with ThreadPoolExecutor(max_workers=get_workers()) as executor:
        for trip in trips:
            # Create the trip url from the trip's stored id
            href = "https://ktelkerkyras.gr/itinerary/" + trip.trip_id
            task = executor.submit(_fetch_stops_for_trip, href)

            futures.append(task)

        for future in futures:
            stops.update(future.result())

    return list(stops)



