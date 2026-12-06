from models.agency import Agency


# This is a dictionary of things we already know and should not change
# If any change happens to any of these (for example url), we must change
# it manually
pre_known = {
    "id": "KTEL-KER",
    "url": "https://ktelkerkyras.gr/",
    "name": "ΚΤΕΛ Κέρκυρας",
    "english_name": "KTEL Corfu",
    "email": "info@ktelkerkyras.gr",
    "phone": "(+30)2661028900",
    "fare_url": "https://ktelkerkyras.gr/itinerary/",
    "timezone": "Europe/Athens"
}


def fetch_agency() -> Agency:
    """
    Finds all the agency info we need.

    Args:
        None
    
    Returns:
        Agency: An agency object
    """
    a = Agency(**pre_known)

    if a.valid():
        return a
    print("ERROR: Missing attributes =", a.missing())
    return None