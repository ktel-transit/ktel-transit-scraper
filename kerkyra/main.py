from pprint import pprint

from fetchers.fetch_agency import fetch_agency
from fetchers.fetch_routes import fetch_routes, fetch_routes_fast


agency = fetch_agency()
routes = fetch_routes_fast()
