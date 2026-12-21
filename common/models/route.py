from dataclasses import dataclass

from pathlib import Path
import sys

COMMON_DIR = Path(__file__).resolve().parents[2] / "common"
if str(COMMON_DIR) not in sys.path:
    sys.path.insert(0, str(COMMON_DIR))

from colors import Colors
from generic import Model

@dataclass
class Route(Model):
    route_id: str = None
    agency_id: str = None
    route_short_name: str = None
    route_long_name: str = None
    route_type: str = "3" # bus type for gtfs
    route_color: str = Colors.ROUTE_COLOR # default blueish color
    route_sort_order: str = 0 # default to 0 if we can't specify an order
    route_desc: str = "" # leave empty in case we can't find a description of the route


