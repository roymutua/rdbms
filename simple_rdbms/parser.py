import re
from typing import Dict, List, Any, Optional, Tuple, Callable

class Parser:
    def __init__(self, sql: str):
        self.tokens = re.findall(r'\w+|[^\w\s]', sql.upper().replace(';', ''))
        self.pos = 0

    def peek(self) -> Optional[str]:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def consume(self, expected: Optional[str] = None) -> str:
        token = self.peek()
        if expected and token != expected:
            raise ValueError(f"Expected {expected}, got {token}")
        self.pos += 1
        return token

    def parse_create(self) -> Tuple[str, List]:
        from .table import Column
        from .data_types import DataType
        self.consume('CREATE')
        self.consume('TABLE')
        table_name = self.consume()
        self.consume('(')
        columns = []
        while self.peek() != ')':
            col_name = self.consume()
            dtype_str = self.consume()
            size = None
            if dtype_str == 'VARCHAR':
                self.consume('(')
                size = int(self.consume())
                self.consume(')')
            dtype = DataType(dtype_str, size)
            is_pk = False
            is_unique = False
            while self.peek() in ('PRIMARY', 'UNIQUE'):
                if self.peek() == 'PRIMARY':
                    self.consume('PRIMARY')
                    self.consume('KEY')
                    is_pk = True
                elif self.peek() == 'UNIQUE':
                    self.consume('UNIQUE')
                    is_unique = True
            columns.append(Column(col_name, dtype, is_pk, is_unique))
            if self.peek() == ',':
                self.consume(',')
        self.consume(')')
        return table_name, columns

    def parse_insert(self) -> Tuple[str, List[Any]]:
        self.consume('INSERT')
        self.consume('INTO')
        table_name = self.consume()
        self.consume('VALUES')
        self.consume('(')
        values = []
        while self.peek() != ')':
            val = self.consume()
            if val.isdigit():
                values.append(int(val))
            elif val in ('TRUE', 'FALSE'):
                values.append(val == 'TRUE')
            else:
                values.append(val.strip("'\""))  # Simple string handling
            if self.peek() == ',':
                self.consume(',')
        self.consume(')')
        return table_name, values

    def parse_select(self) -> Tuple[str, Optional[Callable], Optional[Tuple[str, str, str, str]]]:
        self.consume('SELECT')
        self.consume('*')  # Only * supported
        self.consume('FROM')
        table_name = self.consume()
        where = None
        join = None
        if self.peek() == 'WHERE':
            where = self.parse_where()
        if self.peek() == 'INNER':
            self.consume('INNER')
            self.consume('JOIN')
            join_table = self.consume()
            self.consume('ON')
            left = self.consume()
            self.consume('=')
            right = self.consume()
            join = (join_table, left, '=', right)
        return table_name, where, join

    def parse_where(self) -> Callable[[Dict], bool]:
        self.consume('WHERE')
        return self.parse_expr()

    def parse_expr(self) -> Callable[[Dict], bool]:
        left = self.consume()
        op = self.consume()
        right = self.consume()
        if right.isdigit():
            right = int(right)
        elif right in ('TRUE', 'FALSE'):
            right = right == 'TRUE'
        else:
            right = right.strip("'\"")
        expr = lambda r: self.eval_op(r[left], op, right)
        if self.peek() in ('AND', 'OR'):
            logic = self.consume()
            next_expr = self.parse_expr()
            if logic == 'AND':
                return lambda r: expr(r) and next_expr(r)
            else:
                return lambda r: expr(r) or next_expr(r)
        return expr

    def eval_op(self, a, op, b):
        if op == '=':
            return a == b
        elif op == '!=':
            return a != b
        elif op == '>':
            return a > b
        elif op == '<':
            return a < b
        elif op == '>=':
            return a >= b
        elif op == '<=':
            return a <= b
        raise ValueError(f"Unknown op {op}")

    def parse_update(self) -> Tuple[str, Dict[str, Any], Optional[Callable]]:
        self.consume('UPDATE')
        table_name = self.consume()
        self.consume('SET')
        col = self.consume()
        self.consume('=')
        val = self.consume()
        if val.isdigit():
            val = int(val)
        elif val in ('TRUE', 'FALSE'):
            val = val == 'TRUE'
        else:
            val = val.strip("'\"")
        updates = {col: val}
        where = None
        if self.peek() == 'WHERE':
            where = self.parse_where()
        return table_name, updates, where

    def parse_delete(self) -> Tuple[str, Optional[Callable]]:
        self.consume('DELETE')
        self.consume('FROM')
        table_name = self.consume()
        where = None
        if self.peek() == 'WHERE':
            where = self.parse_where()
        return table_name, where