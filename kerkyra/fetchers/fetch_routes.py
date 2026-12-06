from models.route import Route

# This is a dictionary of things we already know and should not change
# If any change happens to any of these (for example url), we must change
# it manually
pre_known = {
    "id": "",
    "agency_id": "",
    "short_name": "",
    "long_name": "",
    "type": "3",
    "color": "1976D2",
    "sort_order": "",
    "desc": "",
}


def fetch_route() -> Route:
    r = Route(**pre_known)

    if r.valid():
        return r
    print("ERROR: Missing attirbutes for route =", r.missing())
    return None


def fetch_routes() -> list[Route]:
    return None
