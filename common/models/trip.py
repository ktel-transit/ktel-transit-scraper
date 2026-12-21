from dataclasses import dataclass

from pathlib import Path
import sys

COMMON_DIR = Path(__file__).resolve().parents[2] / "common"
if str(COMMON_DIR) not in sys.path:
    sys.path.insert(0, str(COMMON_DIR))

from generic import Model

@dataclass
class Trip(Model):
    route_id: str = None
    service_id: str = None
    trip_id: str = None
    trip_headsign: str = "" # not necessarily needed
    direction_id: str = None # 0 for outgoing 1 for return
    wheelchair_accessible: str = "0" # 0: no info, 1: yes, 2: no