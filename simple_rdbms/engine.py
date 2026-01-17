from .database import Database
from .parser import Parser

class Engine:
    def __init__(self, db: Database):
        self.db = db

    def execute(self, sql: str) -> str:
        parser = Parser(sql)
        cmd = parser.peek()
        if cmd == 'CREATE':
            table_name, columns = parser.parse_create()
            self.db.create_table(table_name, columns)
            return f"Table {table_name} created."
        elif cmd == 'INSERT':
            table_name, values = parser.parse_insert()
            table = self.db.get_table(table_name)
            table.insert(values)
            return "Row inserted."
        elif cmd == 'SELECT':
            table_name, where, join = parser.parse_select()
            table = self.db.get_table(table_name)
            rows = table.select(where)
            if join:
                join_table, left_col, _, right_col = join
                jtable = self.db.get_table(join_table)
                jrows = jtable.rows
                joined = []
                for r in rows:
                    for jr in jrows:
                        if r[left_col] == jr[right_col]:
                            joined.append({**r, **jr})
                rows = joined
            return '\n'.join(str(r) for r in rows) or "No results."
        elif cmd == 'UPDATE':
            table_name, updates, where = parser.parse_update()
            table = self.db.get_table(table_name)
            table.update(updates, where)
            return "Rows updated."
        elif cmd == 'DELETE':
            table_name, where = parser.parse_delete()
            table = self.db.get_table(table_name)
            table.delete(where)
            return "Rows deleted."
        elif cmd == 'SHOW':
            parser.consume('SHOW')
            parser.consume('TABLES')
            return '\n'.join(self.db.tables.keys()) or "No tables."
        else:
            raise ValueError("Unknown command")