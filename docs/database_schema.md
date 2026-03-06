# Database Schema

## Entity Relationship

```
customers (1) ──── (N) sales (N) ──── (1) products
```

## Tables

### customers
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| customer_id | INTEGER | PK, AUTO | Unique customer identifier |
| customer_name | VARCHAR(120) | NOT NULL | Full name |
| email | VARCHAR(200) | NOT NULL, UNIQUE | Email address |
| gender | VARCHAR(20) | NOT NULL | Male, Female, Non-binary |
| age | INTEGER | NOT NULL | Customer age |
| city | VARCHAR(100) | NOT NULL | City of residence |
| state | VARCHAR(50) | NOT NULL | State |
| region | VARCHAR(50) | NOT NULL | Northeast, Southeast, Midwest, West, Southwest |
| signup_date | DATE | NOT NULL | Account creation date |
| segment | VARCHAR(50) | NOT NULL | Enterprise, Mid-Market, Small Business, Consumer |
| is_active | BOOLEAN | DEFAULT TRUE | Whether customer is active |
| created_at | DATETIME | DEFAULT NOW | Record creation timestamp |

### products
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| product_id | INTEGER | PK, AUTO | Unique product identifier |
| product_name | VARCHAR(200) | NOT NULL | Product name |
| category | VARCHAR(80) | NOT NULL | Electronics, Clothing, Home & Garden, etc. |
| subcategory | VARCHAR(80) | NOT NULL | Smartphones, Laptops, Men's Wear, etc. |
| brand | VARCHAR(100) | NOT NULL | Brand name |
| unit_price | FLOAT | NOT NULL | Retail price |
| cost | FLOAT | NOT NULL | Product cost |
| launch_date | DATE | NOT NULL | Product launch date |
| is_active | BOOLEAN | DEFAULT TRUE | Whether product is available |
| created_at | DATETIME | DEFAULT NOW | Record creation timestamp |

### sales
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| sale_id | INTEGER | PK, AUTO | Unique sale identifier |
| customer_id | INTEGER | FK → customers | Buying customer |
| product_id | INTEGER | FK → products | Purchased product |
| order_date | DATE | NOT NULL | Date of purchase |
| quantity | INTEGER | NOT NULL | Units purchased |
| unit_price | FLOAT | NOT NULL | Price at time of sale |
| discount | FLOAT | DEFAULT 0 | Discount rate (0.0–0.25) |
| total_amount | FLOAT | NOT NULL | Final amount (qty * price * (1 - discount)) |
| sales_channel | VARCHAR(50) | NOT NULL | Online, In-Store, Phone, Partner |
| payment_method | VARCHAR(50) | NOT NULL | Credit Card, Debit Card, Wire Transfer, Cash, Financing |
| order_status | VARCHAR(30) | NOT NULL | Completed, Cancelled, Returned, Pending |
| created_at | DATETIME | DEFAULT NOW | Record creation timestamp |

## Seed Data Characteristics

- **300 customers** across 5 US regions with 4 segments
- **~70 products** across 7 categories and 16 subcategories
- **~12,000 sales** spanning 12 months (Jan–Dec 2024)
- Realistic patterns: seasonality, regional variation, category trends
- 85% completed orders, 7% cancelled, 5% returned, 3% pending
- Discount distribution: 55% no discount, up to 25% max
