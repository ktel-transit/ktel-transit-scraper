from dataclasses import dataclass

@dataclass
class Model:
    def missing(self) -> dict:
        """
        Returns a dictionary containing all (key, value) pairs where a value is missing
        """
        return {k: v for k,v in self.__dict__.items() if v == "" or v is None}

    def valid(self) -> bool: 
        """
        Decides if an model object is valid for parsing

        Returns true only if there is are no missing attributes of the class
        """
        return len(self.missing()) == 0