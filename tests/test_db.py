"""Tests for database creation, connection, and seeding."""

from sqlalchemy import inspect, text

from app.db.models import Base, Customer, Product, Sale


def test_tables_exist(seeded_engine):
    """Verify all expected tables are created."""
    inspector = inspect(seeded_engine)
    tables = set(inspector.get_table_names())
    assert "customers" in tables
    assert "products" in tables
    assert "sales" in tables


def test_customers_populated(session):
    """Verify customers were seeded."""
    count = session.query(Customer).count()
    assert count >= 50, f"Expected >= 50 customers, got {count}"


def test_products_populated(session):
    """Verify products were seeded."""
    count = session.query(Product).count()
    assert count >= 20, f"Expected >= 20 products, got {count}"


def test_sales_populated(session):
    """Verify sales were seeded."""
    count = session.query(Sale).count()
    assert count >= 1000, f"Expected >= 1000 sales, got {count}"


def test_customer_fields(session):
    """Verify customer records have all required fields."""
    customer = session.query(Customer).first()
    assert customer is not None
    assert customer.customer_name
    assert customer.email
    assert customer.region
    assert customer.segment
    assert customer.signup_date is not None


def test_product_fields(session):
    """Verify product records have all required fields."""
    product = session.query(Product).first()
    assert product is not None
    assert product.product_name
    assert product.category
    assert product.unit_price > 0
    assert product.cost > 0


def test_sales_foreign_keys(session):
    """Verify sales reference valid customers and products."""
    sale = session.query(Sale).first()
    assert sale is not None
    assert sale.customer_id is not None
    assert sale.product_id is not None

    customer = session.query(Customer).filter_by(customer_id=sale.customer_id).first()
    assert customer is not None

    product = session.query(Product).filter_by(product_id=sale.product_id).first()
    assert product is not None


def test_sales_data_quality(session):
    """Verify sales data has realistic values."""
    sale = session.query(Sale).first()
    assert sale.quantity > 0
    assert sale.unit_price > 0
    assert sale.total_amount > 0
    assert sale.discount >= 0
    assert sale.order_status in ("Completed", "Cancelled", "Returned", "Pending")


def test_multiple_months_exist(seeded_engine):
    """Verify sales span multiple months."""
    with seeded_engine.connect() as conn:
        result = conn.execute(text("""
            SELECT COUNT(DISTINCT strftime('%Y-%m', order_date)) as months
            FROM sales
        """))
        months = result.scalar()
        assert months >= 6, f"Expected sales across >= 6 months, got {months}"


def test_multiple_regions(session):
    """Verify customers come from multiple regions."""
    regions = session.query(Customer.region).distinct().all()
    assert len(regions) >= 3, f"Expected >= 3 regions, got {len(regions)}"
