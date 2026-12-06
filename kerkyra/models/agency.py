from dataclasses import dataclass


@dataclass
class Agency:
    id: str = ""
    name: str = ""
    english_name: str = ""
    url: str = ""
    timezone: str = "Europe/Athens"
    phone: str = ""
    fare_url: str = ""
    email: str = ""

    def missing(self) -> dict:
        """
        Returns a dictionary containing all (key, value) pairs where a value is missing
        """
        return {k: v for k,v in self.__dict__.items() if v == "" or v is None}

    def valid(self) -> bool: 
        """
        Decides if an Agency object is valid for parsing

        Returns true only if there is are no missing attributes of the class
        """
        return len(self.missing()) == 0