from dataclasses import dataclass

@dataclass
class Model:
    def missing(self) -> dict:
        """
        Searches if an attibute of the object is still set to None

        Returns:
            dict: A dictionary containing all (key, value) pairs where a value is missing
        """
        return {k: v for k,v in self.__dict__.items() if v is None}

    def valid(self) -> bool: 
        """
        Decides if a model object is valid for parsing

        Returns:
            bool: True only if there is are no missing attributes of the class, false otherwise
        """
        return len(self.missing()) == 0

    def value_if_valid(self, warn=True) -> list:
        """
        Returns the value of self inside a list or an empty list if it's non-valid. Example usage:
        trips += trip.value_if_valid()

        Returns:
            list: A list holding the object (self) if it's valid or an empty list otherwise
        """
        v = self.valid()
        if not v and warn:
            print("ERROR: Returned empty list []. Missing attributes =", self.missing())
        return [self] if v else []