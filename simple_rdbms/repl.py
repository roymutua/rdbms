from .database import Database
from .engine import Engine

def repl():
    db = Database()
    engine = Engine(db)
    print("Simple RDBMS REPL. Type 'exit' to quit.")
    while True:
        try:
            sql = input("> ").strip()
            if sql.lower() == 'exit':
                break
            result = engine.execute(sql)
            print(result)
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    repl()