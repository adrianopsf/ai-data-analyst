"""Synthetic CRM data generator with realistic patterns."""

import random
from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.db.models import Customer, Product, Sale

FIRST_NAMES = [
    "James", "Mary", "Robert", "Patricia", "John", "Jennifer", "Michael", "Linda",
    "David", "Elizabeth", "William", "Barbara", "Richard", "Susan", "Joseph", "Jessica",
    "Thomas", "Sarah", "Christopher", "Karen", "Charles", "Lisa", "Daniel", "Nancy",
    "Matthew", "Betty", "Anthony", "Margaret", "Mark", "Sandra", "Donald", "Ashley",
    "Steven", "Kimberly", "Paul", "Emily", "Andrew", "Donna", "Joshua", "Michelle",
    "Kenneth", "Carol", "Kevin", "Amanda", "Brian", "Dorothy", "George", "Melissa",
    "Timothy", "Deborah", "Ronald", "Stephanie", "Edward", "Rebecca", "Jason", "Sharon",
    "Jeffrey", "Laura", "Ryan", "Cynthia", "Jacob", "Kathleen", "Gary", "Amy",
    "Nicholas", "Angela", "Eric", "Shirley", "Jonathan", "Anna", "Stephen", "Brenda",
    "Larry", "Pamela", "Justin", "Emma", "Scott", "Nicole", "Brandon", "Helen",
    "Benjamin", "Samantha", "Samuel", "Katherine", "Raymond", "Christine", "Gregory", "Debra",
    "Frank", "Rachel", "Alexander", "Carolyn", "Patrick", "Janet", "Jack", "Catherine",
]
LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
    "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
    "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson",
    "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Walker",
    "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill", "Flores",
    "Green", "Adams", "Nelson", "Baker", "Hall", "Rivera", "Campbell", "Mitchell",
    "Carter", "Roberts", "Gomez", "Phillips", "Evans", "Turner", "Diaz", "Parker",
    "Cruz", "Edwards", "Collins", "Reyes", "Stewart", "Morris", "Morales", "Murphy",
]

REGIONS = {
    "Northeast": {
        "weight": 0.25,
        "states": {
            "New York": ["New York", "Buffalo", "Rochester", "Albany"],
            "Massachusetts": ["Boston", "Cambridge", "Worcester"],
            "Pennsylvania": ["Philadelphia", "Pittsburgh", "Harrisburg"],
            "New Jersey": ["Newark", "Jersey City", "Trenton"],
            "Connecticut": ["Hartford", "New Haven", "Stamford"],
        },
    },
    "Southeast": {
        "weight": 0.30,
        "states": {
            "Florida": ["Miami", "Orlando", "Tampa", "Jacksonville"],
            "Georgia": ["Atlanta", "Savannah", "Augusta"],
            "North Carolina": ["Charlotte", "Raleigh", "Durham"],
            "Virginia": ["Richmond", "Virginia Beach", "Arlington"],
            "Tennessee": ["Nashville", "Memphis", "Knoxville"],
        },
    },
    "Midwest": {
        "weight": 0.15,
        "states": {
            "Illinois": ["Chicago", "Springfield", "Naperville"],
            "Ohio": ["Columbus", "Cleveland", "Cincinnati"],
            "Michigan": ["Detroit", "Grand Rapids", "Ann Arbor"],
            "Minnesota": ["Minneapolis", "Saint Paul", "Rochester"],
        },
    },
    "West": {
        "weight": 0.22,
        "states": {
            "California": ["Los Angeles", "San Francisco", "San Diego", "Sacramento"],
            "Washington": ["Seattle", "Tacoma", "Spokane"],
            "Oregon": ["Portland", "Salem", "Eugene"],
            "Colorado": ["Denver", "Boulder", "Colorado Springs"],
        },
    },
    "Southwest": {
        "weight": 0.08,
        "states": {
            "Texas": ["Houston", "Dallas", "Austin", "San Antonio"],
            "Arizona": ["Phoenix", "Tucson", "Scottsdale"],
            "New Mexico": ["Albuquerque", "Santa Fe"],
        },
    },
}

SEGMENTS = ["Enterprise", "Mid-Market", "Small Business", "Consumer"]
SEGMENT_WEIGHTS = [0.10, 0.20, 0.30, 0.40]

PRODUCTS_CATALOG: dict[str, dict] = {
    "Electronics": {
        "subcategories": {
            "Smartphones": [
                ("iPhone 15 Pro", "Apple", 999, 0.60),
                ("Galaxy S24", "Samsung", 849, 0.58),
                ("Pixel 8", "Google", 699, 0.55),
                ("OnePlus 12", "OnePlus", 599, 0.50),
            ],
            "Laptops": [
                ("MacBook Air M3", "Apple", 1199, 0.62),
                ("ThinkPad X1 Carbon", "Lenovo", 1399, 0.58),
                ("XPS 15", "Dell", 1249, 0.56),
                ("Surface Laptop 6", "Microsoft", 999, 0.60),
            ],
            "Accessories": [
                ("AirPods Pro", "Apple", 249, 0.55),
                ("MX Master 3S", "Logitech", 99, 0.48),
                ("USB-C Hub", "Anker", 49, 0.40),
                ("Webcam C920", "Logitech", 79, 0.45),
            ],
        },
        "seasonal_peak": [11, 12],
        "trend": 1.03,
    },
    "Clothing": {
        "subcategories": {
            "Men's Wear": [
                ("Slim Fit Shirt", "Ralph Lauren", 89, 0.45),
                ("Denim Jacket", "Levi's", 120, 0.42),
                ("Running Sneakers", "Nike", 130, 0.48),
                ("Wool Blazer", "Hugo Boss", 350, 0.50),
            ],
            "Women's Wear": [
                ("Summer Dress", "Zara", 69, 0.38),
                ("Yoga Pants", "Lululemon", 98, 0.52),
                ("Leather Boots", "Steve Madden", 150, 0.44),
                ("Cashmere Sweater", "Nordstrom", 199, 0.48),
            ],
        },
        "seasonal_peak": [3, 4, 9, 10],
        "trend": 0.98,
    },
    "Home & Garden": {
        "subcategories": {
            "Furniture": [
                ("Standing Desk", "FlexiSpot", 399, 0.52),
                ("Ergonomic Chair", "Herman Miller", 899, 0.58),
                ("Bookshelf", "IKEA", 149, 0.35),
            ],
            "Kitchen": [
                ("Coffee Maker", "Breville", 199, 0.50),
                ("Air Fryer", "Ninja", 129, 0.45),
                ("Knife Set", "Wusthof", 249, 0.55),
            ],
            "Garden": [
                ("Robot Mower", "Husqvarna", 799, 0.58),
                ("LED Grow Light", "Spider Farmer", 159, 0.48),
                ("Garden Tool Set", "Fiskars", 59, 0.38),
            ],
        },
        "seasonal_peak": [5, 6, 7],
        "trend": 1.05,
    },
    "Food & Beverage": {
        "subcategories": {
            "Gourmet": [
                ("Artisan Coffee Beans", "Blue Bottle", 24, 0.35),
                ("Organic Olive Oil", "California Olive Ranch", 18, 0.30),
                ("Dark Chocolate Box", "Godiva", 35, 0.42),
            ],
            "Supplements": [
                ("Protein Powder", "Optimum Nutrition", 45, 0.40),
                ("Multivitamin Pack", "Garden of Life", 39, 0.38),
                ("Omega-3 Fish Oil", "Nordic Naturals", 29, 0.35),
            ],
        },
        "seasonal_peak": [12, 1, 2],
        "trend": 1.08,
    },
    "Sports & Outdoors": {
        "subcategories": {
            "Fitness": [
                ("Adjustable Dumbbells", "Bowflex", 349, 0.52),
                ("Yoga Mat Premium", "Manduka", 89, 0.45),
                ("Resistance Bands Set", "TheraBand", 29, 0.35),
            ],
            "Outdoor": [
                ("Hiking Backpack 40L", "Osprey", 179, 0.50),
                ("Camping Tent 4P", "REI Co-op", 299, 0.48),
                ("Trail Running Shoes", "Salomon", 140, 0.46),
            ],
        },
        "seasonal_peak": [4, 5, 6, 7],
        "trend": 1.02,
    },
    "Books & Media": {
        "subcategories": {
            "Books": [
                ("Bestseller Fiction", "Penguin", 16, 0.30),
                ("Business Strategy Book", "HBR Press", 28, 0.35),
                ("Self-Help Guide", "Random House", 19, 0.32),
            ],
            "Digital": [
                ("Online Course Bundle", "Coursera", 49, 0.25),
                ("Audiobook Annual Pass", "Audible", 99, 0.30),
                ("E-book Reader Case", "Amazon", 39, 0.40),
            ],
        },
        "seasonal_peak": [1, 9],
        "trend": 0.95,
    },
    "Beauty & Health": {
        "subcategories": {
            "Skincare": [
                ("Vitamin C Serum", "CeraVe", 22, 0.35),
                ("Moisturizer SPF 30", "La Roche-Posay", 35, 0.40),
                ("Retinol Cream", "The Ordinary", 12, 0.30),
            ],
            "Hair Care": [
                ("Repair Shampoo", "Olaplex", 30, 0.42),
                ("Hair Dryer Pro", "Dyson", 399, 0.55),
                ("Styling Cream", "Aveda", 25, 0.38),
            ],
        },
        "seasonal_peak": [2, 5, 12],
        "trend": 1.06,
    },
}

CHANNELS = ["Online", "In-Store", "Phone", "Partner"]
CHANNEL_WEIGHTS = [0.50, 0.28, 0.10, 0.12]

PAYMENT_METHODS = ["Credit Card", "Debit Card", "Wire Transfer", "Cash", "Financing"]
PAYMENT_WEIGHTS = [0.40, 0.25, 0.15, 0.10, 0.10]

ORDER_STATUSES = ["Completed", "Cancelled", "Returned", "Pending"]
STATUS_WEIGHTS = [0.85, 0.07, 0.05, 0.03]


def _pick_region() -> tuple[str, str, str]:
    """Return (region, state, city) based on regional weights."""
    region = random.choices(
        list(REGIONS.keys()), weights=[r["weight"] for r in REGIONS.values()], k=1
    )[0]
    states = REGIONS[region]["states"]
    state = random.choice(list(states.keys()))
    city = random.choice(states[state])
    return region, state, city


def generate_customers(n: int = 300, seed: int = 42) -> list[dict]:
    """Generate synthetic customer records."""
    random.seed(seed)
    customers = []
    emails_seen: set[str] = set()

    for i in range(1, n + 1):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        name = f"{first} {last}"

        base_email = f"{first.lower()}.{last.lower()}"
        email = f"{base_email}@example.com"
        counter = 1
        while email in emails_seen:
            email = f"{base_email}{counter}@example.com"
            counter += 1
        emails_seen.add(email)

        gender = random.choice(["Male", "Female", "Non-binary"])
        age = random.randint(18, 72)
        region, state, city = _pick_region()
        segment = random.choices(SEGMENTS, weights=SEGMENT_WEIGHTS, k=1)[0]

        # Signup dates spread over ~2 years before the data period
        signup_date = date(2022, 1, 1) + timedelta(days=random.randint(0, 730))

        # 15% inactive
        is_active = random.random() > 0.15

        customers.append(
            {
                "customer_id": i,
                "customer_name": name,
                "email": email,
                "gender": gender,
                "age": age,
                "city": city,
                "state": state,
                "region": region,
                "signup_date": signup_date,
                "segment": segment,
                "is_active": is_active,
            }
        )

    return customers


def generate_products(seed: int = 42) -> list[dict]:
    """Generate product catalog from the predefined catalog."""
    random.seed(seed)
    products = []
    pid = 1

    for category, cat_data in PRODUCTS_CATALOG.items():
        for subcategory, items in cat_data["subcategories"].items():
            for product_name, brand, price, cost_ratio in items:
                launch_date = date(2022, 1, 1) + timedelta(days=random.randint(0, 600))
                products.append(
                    {
                        "product_id": pid,
                        "product_name": product_name,
                        "category": category,
                        "subcategory": subcategory,
                        "brand": brand,
                        "unit_price": float(price),
                        "cost": round(price * cost_ratio, 2),
                        "launch_date": launch_date,
                        "is_active": random.random() > 0.05,
                    }
                )
                pid += 1

    return products


def _monthly_seasonality(month: int, peak_months: list[int]) -> float:
    """Return a multiplier based on whether the month is a peak month."""
    if month in peak_months:
        return 1.4 + random.uniform(0, 0.3)
    return 0.7 + random.uniform(0, 0.5)


def generate_sales(
    customers: list[dict],
    products: list[dict],
    n: int = 12000,
    year: int = 2024,
    seed: int = 42,
) -> list[dict]:
    """Generate synthetic sales with realistic patterns."""
    random.seed(seed)
    sales = []

    active_customer_ids = [c["customer_id"] for c in customers if c["is_active"]]
    inactive_customer_ids = [c["customer_id"] for c in customers if not c["is_active"]]
    customer_segments = {c["customer_id"]: c["segment"] for c in customers}
    product_categories = {p["product_id"]: p["category"] for p in products}
    product_prices = {p["product_id"]: p["unit_price"] for p in products}

    # Build category-to-products mapping
    cat_products: dict[str, list[int]] = {}
    for p in products:
        if p["is_active"]:
            cat_products.setdefault(p["category"], []).append(p["product_id"])

    categories = list(PRODUCTS_CATALOG.keys())
    cat_trend = {cat: PRODUCTS_CATALOG[cat]["trend"] for cat in categories}
    cat_peaks = {cat: PRODUCTS_CATALOG[cat]["seasonal_peak"] for cat in categories}

    # Distribute sales across 12 months
    base_per_month = n // 12
    sale_id = 1

    for month in range(1, 13):
        # Calculate how many sales this month per category
        month_start = date(year, month, 1)
        if month == 12:
            month_end = date(year, 12, 31)
        else:
            month_end = date(year, month + 1, 1) - timedelta(days=1)
        days_in_month = (month_end - month_start).days + 1

        for category in categories:
            pids = cat_products.get(category, [])
            if not pids:
                continue

            seasonality = _monthly_seasonality(month, cat_peaks[category])
            trend_factor = cat_trend[category] ** ((month - 1) / 11)
            cat_share = len(pids) / sum(len(v) for v in cat_products.values())

            month_sales_count = int(base_per_month * cat_share * seasonality * trend_factor)

            for _ in range(month_sales_count):
                # 5% of sales come from inactive customers (they bought before going inactive)
                if random.random() < 0.05 and inactive_customer_ids:
                    cid = random.choice(inactive_customer_ids)
                else:
                    cid = random.choice(active_customer_ids)

                pid = random.choice(pids)
                order_date = month_start + timedelta(days=random.randint(0, days_in_month - 1))

                # Quantity depends on segment
                seg = customer_segments[cid]
                if seg == "Enterprise":
                    qty = random.choices([1, 2, 3, 5, 10], weights=[20, 30, 25, 15, 10], k=1)[0]
                elif seg == "Mid-Market":
                    qty = random.choices([1, 2, 3, 5], weights=[30, 35, 25, 10], k=1)[0]
                else:
                    qty = random.choices([1, 2, 3], weights=[60, 30, 10], k=1)[0]

                price = product_prices[pid]

                # Discount logic
                discount_pct = random.choices(
                    [0.0, 0.05, 0.10, 0.15, 0.20, 0.25],
                    weights=[55, 15, 12, 8, 6, 4],
                    k=1,
                )[0]

                total = round(qty * price * (1 - discount_pct), 2)

                channel = random.choices(CHANNELS, weights=CHANNEL_WEIGHTS, k=1)[0]
                payment = random.choices(PAYMENT_METHODS, weights=PAYMENT_WEIGHTS, k=1)[0]
                status = random.choices(ORDER_STATUSES, weights=STATUS_WEIGHTS, k=1)[0]

                sales.append(
                    {
                        "sale_id": sale_id,
                        "customer_id": cid,
                        "product_id": pid,
                        "order_date": order_date,
                        "quantity": qty,
                        "unit_price": price,
                        "discount": discount_pct,
                        "total_amount": total,
                        "sales_channel": channel,
                        "payment_method": payment,
                        "order_status": status,
                    }
                )
                sale_id += 1

    return sales


def seed_database(session: Session, n_customers: int = 300, n_sales: int = 12000) -> dict:
    """Populate the database with synthetic data. Returns record counts."""
    customers_data = generate_customers(n=n_customers)
    products_data = generate_products()
    sales_data = generate_sales(customers_data, products_data, n=n_sales)

    session.bulk_insert_mappings(Customer, customers_data)
    session.bulk_insert_mappings(Product, products_data)
    session.bulk_insert_mappings(Sale, sales_data)
    session.commit()

    return {
        "customers": len(customers_data),
        "products": len(products_data),
        "sales": len(sales_data),
    }
