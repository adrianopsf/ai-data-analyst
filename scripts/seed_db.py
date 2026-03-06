"""Populate the database with synthetic CRM data."""

from app.db.connection import check_connection, engine, get_session, init_db
from app.db.seed import seed_database


def main():
    print("Checking database connection...")
    if not check_connection():
        print("ERROR: Cannot connect to database. Is PostgreSQL running?")
        print("  Run: docker compose up db -d")
        return

    print("Ensuring tables exist...")
    init_db()

    print("Seeding database with synthetic CRM data...")
    session = get_session()
    try:
        counts = seed_database(session)
        print(f"Seeded successfully:")
        print(f"  Customers: {counts['customers']}")
        print(f"  Products:  {counts['products']}")
        print(f"  Sales:     {counts['sales']}")
    except Exception as e:
        session.rollback()
        print(f"ERROR: {e}")
    finally:
        session.close()


if __name__ == "__main__":
    main()
