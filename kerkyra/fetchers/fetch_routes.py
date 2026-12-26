
from pathlib import Path
import sys

COMMON_DIR = Path(__file__).resolve().parents[2] / "common"
if str(COMMON_DIR) not in sys.path:
    sys.path.insert(0, str(COMMON_DIR))


from models.route import Route
from mhtml import get_text, extract_first_tag_text

from pprint import pprint
from bs4 import BeautifulSoup

# This is a dictionary of things we already know and should not change
# If any change happens to any of these we must change it manually
pre_known = {
    "agency_id": "KTEL-KER",
    "route_type": "3",
    "route_color": "1976D2",
}

# Kerkyra has 2 "regions" south and north. Each one has its own routes listed in the following links
BASE_URLS = [
    "https://ktelkerkyras.gr/route/notia-kerkyra/",
    "https://ktelkerkyras.gr/route/voreia-kerkyra/"   
]


def _get_route_long_name(text: str) -> str | None:
    """
    Finds the route long name given the route link. This is the outbound route name, 
    which is considered the standard route name. Trips compute the return name.
    
    Args:
        text (str): The web page text to search for the route name

    Returns:
        str: The full long name of the route or None in case it can't find it.
    """
    soup = BeautifulSoup(text, 'lxml')
    # Take the first element with this href
    link = soup.select_one('a[href="#ktel-tab-outbound"]')
    if link is None:
        return None

    return " - ".join(link.get_text(' ', strip=True).split(" ", 1))

def _get_route_long_name_guess(info: str, sep: str) -> str | None:
    """
    Finds the route long name only by looking at the route destination info. Since
    all route names have "Κέρκυρα" as source, we can guess the route info like so:
    "Κέρκυρα - " + dest

    Args:
        name (str): The route's destination only rout info, for example Α1 - Άγιος Στέφανος
        sep (str): The separator with which to split the route info. Required since different occurences use different separators. Use spaces around the sep value.

    Returns:
        str: The full long name of the route or None in case of an error.
    """
    try:
        # Split the name given to get the destination part
        _, dest = info.split(sep, 1)
        return "Κέρκυρα - " + dest
    except Exception as e:
        print("ERROR: Could not extract route name for given input: ", info)
        return None


def _fetch_routes_fast(base_url: str) -> list[Route]:
    """
    Creates all routes given a base url, without visiting each page separately.

    Args:
        base_url (str): One of the base urls that contain routes (voreia, notia)

    Returns:
        list[Route]: A list of all routes found in the base url.
    """
    routes: list[Route] = []

    for name, href in fetch_routes_info(base_url):
        r = Route(**pre_known)
        try:
            r.route_id, _ = name.split(maxsplit=1) # split in the first space
            r.route_short_name = r.route_id

            # Try to guess the long name only by looking at the id - destination text
            r.route_long_name = _get_route_long_name_guess(name, " ")
    
            # Fallback to slow path if guessing can't work
            if r.route_long_name is None:
                text = get_text(href)
                if text is None:
                    continue
                r.route_long_name = _get_route_long_name(text)

            routes += r.value_if_valid()

        except Exception as e:
            print("ERROR: Could not extract name info for route with href = ", href, "exception: ", e)
            continue
    return routes            

def fetch_routes_info(base_url: str) -> list[tuple[str, str]]:
    """
    Finds all route names and hrefs for all the routes without visiting each route page individually

    Args:
        base_url (str): One of the base urls that contain routes (voreia, notia)

    Returns:
        list[tuple[str, str]]: A list of (name, href) tuples, for each route 
    """
    text = get_text(base_url)
    if text is None:
        return []
    
    soup = BeautifulSoup(text, 'lxml')
    # Constrain the results to the container including routes so as not to get irrelevant stuff in
    results = soup.select('.bus-lines a[href]')

    return [(x.get_text(" ", strip=True), x['href']) for x in results]

def fetch_routes_fast() -> list[Route]:
    """
    Finds all routes and creates Route objects. This is the improved version of fetch_routes() and should be preferred.

    Returns:
        list[Route]: A list of Route objects found in the base urls.
    """
    routes: list[Route] = []

    for base_url in BASE_URLS:
        routes.extend(_fetch_routes_fast(base_url))

    return routes