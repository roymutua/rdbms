from typing import Any, Optional

class DataType:
    def __init__(self, name: str, size: Optional[int] = None):
        self.name = name
        self.size = size

    def validate(self, value: Any) -> Any:
        if self.name == 'INT':
            if not isinstance(value, int):
                raise ValueError(f"Expected INT, got {type(value)}")
            return value
        elif self.name == 'VARCHAR':
            if not isinstance(value, str):
                raise ValueError(f"Expected VARCHAR, got {type(value)}")
            if self.size and len(value) > self.size:
                raise ValueError(f"Value too long for VARCHAR({self.size})")
            return value
        elif self.name == 'BOOL':
            if not isinstance(value, bool):
                raise ValueError(f"Expected BOOL, got {type(value)}")
            return value
        raise ValueError(f"Unknown type {self.name}")