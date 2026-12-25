from dataclasses import dataclass

from pathlib import Path
import sys

COMMON_DIR = Path(__file__).resolve().parents[2] / "common"
if str(COMMON_DIR) not in sys.path:
    sys.path.insert(0, str(COMMON_DIR))

from generic import Model

@dataclass
class Calendar(Model):
    service_id: str = None
    monday: str = None
    tuesday: str = None
    wednesday: str = None
    thursday: str = None
    friday: str = None
    saturday: str = None
    sunday: str = None
    start_date: str = None
    end_date: str = None

    def set_days(self, binary_service_id: str) -> None:
        """
        Sets service_id = binary_service_id and days appropriately. A valid binary service id, for example 1111100 must be passed.
        
        Args:
            binary_service_id (str): The binary service id to set.
        """
        self.service_id = binary_service_id
        self.monday = binary_service_id[0]
        self.tuesday = binary_service_id[1]
        self.wednesday = binary_service_id[2]
        self.thursday = binary_service_id[3]
        self.friday = binary_service_id[4]
        self.saturday = binary_service_id[5]
        self.sunday = binary_service_id[6]

    def value_if_valid(self, warn=True) -> set:
        """
        Returns the value of self inside a set or an empty set if it's non-valid. Example usage:
        calendars += calendar.value_if_valid()

        Returns:
            set: A set holding the object (self) if it's valid or an empty set otherwise
        """
        v = self.valid()
        if not v and warn:
            print("ERROR: Returned empty set {}. Missing attributes =", self.missing())
        return {self} if v else {} 

    def __hash__(self):
        return int(self.service_id)

    def __eq__(self, other):
        return self.service_id == other.service_id