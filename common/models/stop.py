from dataclasses import dataclass

from pathlib import Path
import sys

COMMON_DIR = Path(__file__).resolve().parents[2] / "common"
if str(COMMON_DIR) not in sys.path:
    sys.path.insert(0, str(COMMON_DIR))

from generic import Model

@dataclass
class Stop(Model):
    stop_id: str = None
    stop_name: str = None
    stop_lat: str = None
    stop_lon: str = None
    stop_desc: str = ""
    wheelchair_boarding: str = 0 # 0: no info, 1: yes, 2: no

    def value_if_valid(self, warn=True) -> set:
        """
        Returns the value of self inside a set or an empty set if it's non-valid. Example usage:
        stops += stop.value_if_valid()

        Returns:
            set: A set holding the object (self) if it's valid or an empty set otherwise
        """
        v = self.valid()
        if not v and warn:
            print("ERROR: Returned empty set {}. Missing attributes =", self.missing())
        return {self} if v else {} 

    def __hash__(self):
        return hash(self.stop_id)

    def __eq__(self, other):
        return self.stop_id == other.stop_id