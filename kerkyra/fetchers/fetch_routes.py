
from pathlib import Path
import sys

COMMON_DIR = Path(__file__).resolve().parents[2] / "common"
if str(COMMON_DIR) not in sys.path:
    sys.path.insert(0, str(COMMON_DIR))


from models.route import Route
from mhtml import get_text, extract_first_tag_text

from bs4 import BeautifulSoup
from pprint import pprint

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

def _fetch_route_links(base_urls: list[str]) -> list[str]:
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
            print("ERROR: No text retrieved from base url =", base_url)
            continue

        # Alternative way of doing it
        # doc = html.fromstring(text)
        # for href in doc.xpath("//a[@href]/@href"):
        soup = BeautifulSoup(text, 'lxml')
        for link in soup.find_all('a', href = True):
            href = link.get('href')
            # TODO: Must check for school trips. Right now there are none but we should check anyway.
            if href.find("https://ktelkerkyras.gr/route/a") >= 0 or href.find("https://ktelkerkyras.gr/route/b") >= 0 :
                route_links.add(href)
    return route_links


def _fetch_route(route_url: str) -> Route:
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
        print("ERROR: No text retrieved from route url =", route_url)
        return None

    title = extract_first_tag_text(text, "h1")
    if title is None:
        print("ERROR: Could not find h1 for route url =", route_url)
        return None
    
    try:
        r.id, dest = title.split(" - ", 1)
        r.short_name = r.id
        r.long_name = "Κέρκυρα - " + dest
    except Exception as e:
        print("ERROR: Could not extract info for route = ", title)
        return None

    if r.valid():
        return r
    print("ERROR: Missing attirbutes for route =", r.missing())
    return None


def fetch_routes() -> list[Route]:
    route_links = _fetch_route_links(BASE_URLS)
    routes: list[Route] = []
    for route_link in route_links:
        r = _fetch_route(route_link)
        if r is None: 
            continue
        routes.append(r)

    return routes
