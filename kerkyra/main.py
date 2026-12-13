from pprint import pprint

from fetchers.fetch_agency import fetch_agency
from fetchers.fetch_routes import fetch_routes


pprint(fetch_agency())
pprint(fetch_routes())