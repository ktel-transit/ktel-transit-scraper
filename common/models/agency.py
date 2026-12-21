from pathlib import Path
import sys

COMMON_DIR = Path(__file__).resolve().parents[2] / "common"
if str(COMMON_DIR) not in sys.path:
    sys.path.insert(0, str(COMMON_DIR))

from dataclasses import dataclass

from generic import Model


@dataclass
class Agency(Model):
    agency_id: str = None
    agency_name: str = None
    agency_url: str = None
    agency_timezone: str = "Europe/Athens"
    agency_phone: str = None
    agency_fare_url: str = None
    agency_email: str = None

    