from typing import Dict, List, Any, Callable, Optional
from .data_types import DataType

class Column:
    def __init__(self, name: str, dtype: DataType, is_pk: bool = False, is_unique: bool = False):
        self.name = name
        self.dtype = dtype
        self.is_pk = is_pk
        self.is_unique = is_unique

class Table:
    def __init__(self, name: str, columns: List[Column]):
        self.name = name
        self.columns = columns
        self.rows: List[Dict[str, Any]] = []
        self.indexes: Dict[str, Dict[Any, List[int]]] = {}  # col -> {value -> [row_indices]}
        self.pk_col = next((c.name for c in columns if c.is_pk), None)
        for col in columns:
            if col.is_pk or col.is_unique:
                self.indexes[col.name] = {}

    def insert(self, values: List[Any]):
        if len(values) != len(self.columns):
            raise ValueError("Value count mismatch")
        row = {}
        for col, val in zip(self.columns, values):
            row[col.name] = col.dtype.validate(val)
        # Check constraints
        for col in self.columns:
            if col.is_pk or col.is_unique:
                val = row[col.name]
                if val in self.indexes[col.name]:
                    raise ValueError(f"Unique constraint violation on {col.name}")
                self.indexes[col.name][val] = []
        # Add row
        idx = len(self.rows)
        self.rows.append(row)
        for col in self.columns:
            if col.is_pk or col.is_unique:
                self.indexes[col.name][row[col.name]].append(idx)

    def select(self, where: Optional[Callable[[Dict], bool]] = None) -> List[Dict]:
        return [r for r in self.rows if not where or where(r)]

    def update(self, updates: Dict[str, Any], where: Optional[Callable[[Dict], bool]] = None):
        for i, row in enumerate(self.rows):
            if not where or where(row):
                for col_name, val in updates.items():
                    col = next(c for c in self.columns if c.name == col_name)
                    new_val = col.dtype.validate(val)
                    # Update indexes if needed
                    if col_name in self.indexes:
                        old_val = row[col_name]
                        self.indexes[col_name][old_val].remove(i)
                        if not self.indexes[col_name][old_val]:
                            del self.indexes[col_name][old_val]
                        if new_val not in self.indexes[col_name]:
                            self.indexes[col_name][new_val] = []
                        self.indexes[col_name][new_val].append(i)
                    row[col_name] = new_val

    def delete(self, where: Optional[Callable[[Dict], bool]] = None):
        to_delete = [i for i, r in enumerate(self.rows) if not where or where(r)]
        for i in reversed(to_delete):
            row = self.rows[i]
            for col_name in self.indexes:
                val = row[col_name]
                self.indexes[col_name][val].remove(i)
                if not self.indexes[col_name][val]:
                    del self.indexes[col_name][val]
            del self.rows[i]