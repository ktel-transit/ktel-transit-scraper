from pathlib import Path
import sys

COMMON_DIR = Path(__file__).resolve().parents[2] / "common"
if str(COMMON_DIR) not in sys.path:
    sys.path.insert(0, str(COMMON_DIR))

from models.trip import Trip
from models.calendar import Calendar

from datetime import datetime, timedelta


# This is a dictionary of things we already know and should not change
# If any change happens to any of these, we must change it manually
pre_known = {}

def fetch_calendar(trips: list[Trip]) -> list[Calendar]:
    """
    Creates a list of calendar objects based on trips' service ids.
    
    Returns:
        list[Calendar]: The calendar object list for the service ids given (from trips)
    """

    # Use yesterday's date to be sure. No actual start/end dates are fetched
    start_date = (datetime.now() - timedelta(days=1))

    # Compute one year later to always have a great margin
    end_date = start_date + timedelta(days=365)

    # Use the format yyyymmdd
    start_date = start_date.strftime("%Y%m%d")
    end_date = end_date.strftime("%Y%m%d")

    calendars = set()

    for t in trips:
        c = Calendar(**pre_known)
        c.set_days(t.service_id)
        c.start_date = start_date
        c.end_date = end_date

        calendars.update(c.value_if_valid())
    
    return list(calendars)
