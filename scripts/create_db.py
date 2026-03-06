"""Create all database tables."""

from app.db.connection import check_connection, engine, init_db


def main():
    print("Checking database connection...")
    if not check_connection():
        print("ERROR: Cannot connect to database. Is PostgreSQL running?")
        print("  Run: docker compose up db -d")
        return

    print("Creating tables...")
    init_db()
    print("Done. Tables created successfully.")


if __name__ == "__main__":
    main()
