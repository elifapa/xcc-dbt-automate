from enum import Enum


class Layers(Enum):
    STAGING = ("stg", 1)
    SCD2 = ("scd2", 2)
    MART = ("mart", 3)
    
    @property
    def precedence(self):
        return self.value[1]
    
    @property
    def layer_name(self):
        return self.value[0]
    
    def __lt__(self, other):
        return self.precedence < other.precedence