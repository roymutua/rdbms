from typing import Dict, List
from .table import Table, Column

class Database:
    def __init__(self):
        self.tables: Dict[str, Table] = {}

    def create_table(self, name: str, columns: List[Column]):
        if name in self.tables:
            raise ValueError(f"Table {name} already exists")
        self.tables[name] = Table(name, columns)

    def get_table(self, name: str) -> Table:
        if name not in self.tables:
            raise ValueError(f"Table {name} does not exist")
        return self.tables[name]