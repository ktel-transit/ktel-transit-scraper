from pathlib import Path
import sys

COMMON_DIR = Path(__file__).resolve().parents[2] / "common"
if str(COMMON_DIR) not in sys.path:
    sys.path.insert(0, str(COMMON_DIR))

from dataclasses import dataclass

from generic import Model


@dataclass
class Agency(Model):
    id: str = None
    name: str = None
    english_name: str = None
    url: str = None
    timezone: str = "Europe/Athens"
    phone: str = None
    fare_url: str = None
    email: str = None

    