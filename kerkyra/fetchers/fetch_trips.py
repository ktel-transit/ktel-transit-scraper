from pathlib import Path
import sys

COMMON_DIR = Path(__file__).resolve().parents[2] / "common"
if str(COMMON_DIR) not in sys.path:
    sys.path.insert(0, str(COMMON_DIR))


from concurrent.futures import ThreadPoolExecutor
import re
import json

from models.trip import Trip
from fetchers.fetch_routes import fetch_routes_info, BASE_URLS
from mhtml import get_text

# This is a dictionary of things we already know and should not change
# If any change happens to any of these, we must change it manually
pre_known = {
    "trip_headsign": "",
    "wheelchair_accessible": "0",
}


def _fetch_trips_for_route(name: str, href: str) -> list[Trip]:
    """
    Visits a route url and gathers all of its trips, both outgoing and return

    Args:
        name (str): The name of the route in the form (id, dest)
        href (str): The url of the route to scrape

    Returns:
        list[Trip]: A list of trips all tied to a specific route
    """
    text = get_text(href)
    if text is None:
        return []

    # Match the JSON object assigned to `var ktelData = {...};`
    match = re.search(r"var\s+ktelData\s*=\s*(\{.*?\});", text)
    if not match:
        return []

    data = json.loads(match.group(1))

    trips: list[Trip] = []

    service_ids = set()

     # The route id is the same for all trips, extract once
    route_id, _ = name.split(maxsplit=1)
    for direction, info in data.items():
        # direction is either outbound or return
        direction_id = 0 if direction == "outbound" else 1

        # pprint(info['items'])
        for item in info["items"]:
            # each item['days'] contains a list of booleans saying which days it covers
            # we transform this to a binary string True, True, False ... -> 110 ...
            bnr = int("".join("1" if d else "0" for d in item['days']), 2)
            
            # Add to the set so that we can translate it later on
            service_ids.add(bnr)  

            # Use the href as trip id
            trip_id = item['href'].rsplit('/', 2)[-2]

            t = Trip(**pre_known)
            t.route_id = route_id
            t.service_id = bnr
            t.trip_id = trip_id
            t.trip_headsign = f"{info["origin"]} - {info["destination"]}"
            t.direction_id = direction_id

            trips += t.value_if_valid()

    return trips


def fetch_trips() -> list[Trip]:
    """
    Finds all trips for each route.

    Returns:
        list[Trip]: A list of all trips, each one with its route_id set
    """
    trips: list[Trip] = []
    futures = []

    with ThreadPoolExecutor(max_workers=6) as executor:
        for base_url in BASE_URLS:
            routes_info = fetch_routes_info(base_url)

            # Create all tasks first and let them run concurrently
            for name, href in routes_info:
                task = executor.submit(_fetch_trips_for_route, name, href)
                futures.append(task)

        # Retrieve the results from all futures
        for future in futures:
            trips.extend(future.result())

    return trips

