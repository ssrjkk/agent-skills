"""Run the static ClickHouse fixture in the in-process chDB engine."""
from pathlib import Path

from chdb.session import Session


def main() -> None:
    fixture = Path(__file__).with_name("events.sql")
    with Session() as db:
        print(db.query("SELECT version()"))
        # This deliberately handles only the bundled SQL, with no semicolons
        # inside quoted values. It is not a general SQL script parser.
        for statement in fixture.read_text(encoding="utf-8").split(";"):
            if statement.strip():
                print(db.query(statement))


if __name__ == "__main__":
    main()
