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
    id: str = ""
    agency_id: str = ""
    short_name: str = ""
    long_name: str = ""
    type: str = "3" # bus type for gtfs
    color: str = Colors.ROUTE_COLOR # default blueish color
    sort_order: str = ""
    desc: str = ""


