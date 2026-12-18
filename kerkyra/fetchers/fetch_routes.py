
from pathlib import Path
import sys

COMMON_DIR = Path(__file__).resolve().parents[2] / "common"
if str(COMMON_DIR) not in sys.path:
    sys.path.insert(0, str(COMMON_DIR))


from models.route import Route
from mhtml import get_text, extract_first_tag_text

from bs4 import BeautifulSoup
from pprint import pprint
from lxml import html

# This is a dictionary of things we already know and should not change
# If any change happens to any of these (for example url), we must change
# it manually
pre_known = {
    "agency_id": "KTEL-KER",
    "type": "3",
    "color": "1976D2",
}

# Kerkyra has 2 "regions" south and north. Each one has its own routes listed in the following links
BASE_URLS = [
    "https://ktelkerkyras.gr/route/notia-kerkyra/",
    "https://ktelkerkyras.gr/route/voreia-kerkyra/"   
]

def _href_is_route(href: any) -> bool:
    # TODO: Must check for school trips. Right now there are none but we should check anyway.
    return href.find("https://ktelkerkyras.gr/route/a") >= 0 or href.find("https://ktelkerkyras.gr/route/b") >= 0 

def _fetch_route_links(base_urls: list[str]) -> set[str]:
    """
    Finds all route links that we should check for route info

    Args:
        base_urls (list[str]): A list of base urls that contain all the route urls

    Returns:
        set: A set of urls to scrape.
    """
    route_links: set[str] = set()
    for base_url in base_urls:
        text = get_text(base_url)
        if text is None:
            continue

        soup = BeautifulSoup(text, 'lxml')
        # Constrain the results to the container including routes so as not to get irrelevant stuff in
        results = soup.select('.bus-lines a[href]')
        for link in results:
            href = link.get('href')
            if _href_is_route(href):
                route_links.add(href)
    return route_links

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
    results = soup.select('#ui-id-1')
    print(results)
    for link in soup.find_all('a', href=True):
        href = link.get('href')
        if href == "#ktel-tab-outbound":
            return link.get('text')

    return None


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


def _fetch_route(route_url: str) -> Route | None:
    """
    Finds info needed about a route in the given url

    Args:
        route_url (str): The route url to search

    Returns:
        Route: A route object with the filled info or None if some were missing
    """
    r = Route(**pre_known)

    text = get_text(route_url)
    if text is None:
        return None

    title = extract_first_tag_text(text, "h1")
    if title is None:
        return None
    
    try:
        sep = " - "
        r.id, _ = title.split(sep, 1)
        r.short_name = r.id

        # Try to guess the long name only by looking at the id - destination text
        r.long_name = _get_route_long_name_guess(title, sep)

        # Fallback to slow path if guessing can't work
        if r.long_name is None:
            r.long_name = _get_route_long_name(text)

    except Exception as e:
        print("ERROR: Could not extract info for route = ", title, "exception: ", e)
        return None

    if r.valid():
        return r
    print("ERROR: Missing attirbutes for route =", r.missing())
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
    text = get_text(base_url)
    if text is None:
        return []
    
    soup = BeautifulSoup(text, 'lxml')
    # Constrain the results to the container including routes so as not to get irrelevant stuff in
    results = soup.select('.bus-lines a[href]')
    for link in results:
        href = link['href']
        if _href_is_route(href):
            r = Route(**pre_known)
            try:
                info = link.get_text(" ", strip=True)
                r.id, _ = info.split(maxsplit=1) # split in the first space

                r.short_name = r.id

                 # Try to guess the long name only by looking at the id - destination text
                r.long_name = _get_route_long_name_guess(info, " ")
        
                # Fallback to slow path if guessing can't work
                if r.long_name is None:
                    text = get_text(href)
                    if text is None:
                        continue
                    r.long_name = _get_route_long_name(text)
                routes.append(r)


            except Exception as e:
                print("ERROR: Could not extract info for route with href = ", href, "exception: ", e)
                continue
    return routes
            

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

def fetch_routes() -> list[Route]:
    """
    Finds all routes and creates Route objects.

    Returns:
        list[Route]: A list of Route objects found in the base urls.
    """
    route_links = _fetch_route_links(BASE_URLS)
    routes: list[Route] = []
    for route_link in list(route_links)[:4]:
        r = _fetch_route(route_link)
        if r is None: 
            continue
        routes.append(r)

    return routes
