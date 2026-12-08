import os
import mysql.connector
from werkzeug.security import generate_password_hash

DB = dict(
    host=os.getenv("DB_HOST", "127.0.0.1"),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", ""),
    database=os.getenv("DB_NAME", "shopsphere_db"),
    port=int(os.getenv("DB_PORT", "3306")),
)

# Product-specific Unsplash photographs. Each seeded item receives its own image.
PHOTO_IDS = [
    "1505740420928-5e560c06d30e", "1590658268037-6bf12165a8df",
    "1546435770-a3e426bf472b", "1523275335684-37898b6baf30",
    "1553062407-98eeb64c6a62", "1542291026-7eec264c27ff",
    "1529139574466-a303027c1d8b", "1515886657613-9f3515b0c78f",
    "1544947950-fa07a98d237f", "1512820790803-83ca734da794",
    "1514228742587-6b1558fcca3d", "1507473885765-e6ed057f782c",
    "1494438639946-1ebd1d20bf85", "1503602642458-232111445657",
    "1544367567-0f2fcb009e0b", "1518611012118-696072aa579a",
    "1531346878377-a5be20888e57", "1455390582262-044cdead277a",
    "1608248543803-ba4f8c70ae0b", "1556228720-195a672e8a03",
    "1511499767150-a48a237f0083", "1524805444758-089113d48a6d",
    "1503602642458-232111445657", "1526170375885-4d8ecf77b99f",
    "1498049794561-7780e7231661", "1523275335684-37898b6baf30",
    "1515377905703-c4788e51af15", "1529139574466-a303027c1d8b",
    "1512820790803-83ca734da794", "1543002588-bfa74002ed7e",
    "1494438639946-1ebd1d20bf85", "1513506003901-1e6a229e2d15",
    "1518611012118-696072aa579a", "1571019613454-1cb2f99b2d8b",
    "1455390582262-044cdead277a", "1583485088034-697b5bc54ccd",
    "1556228720-195a672e8a03", "1608248543803-ba4f8c70ae0b",
    "1511499767150-a48a237f0083", "1524805444758-089113d48a6d",
]

products = [
    ("Wireless headphones", 1, 2499, 10, 24),
    ("Minimal wrist watch", 8, 1899, 5, 19),
    ("Everyday backpack", 2, 1599, 12, 20),
    ("Ceramic coffee mug", 4, 499, 0, 42),
    ("Desk lamp", 4, 1299, 8, 16),
    ("Classic novel", 3, 399, 0, 60),
    ("Yoga mat", 5, 899, 5, 27),
    ("Notebook set", 6, 299, 0, 80),
    ("Sunglasses", 8, 799, 15, 25),
    ("Skincare kit", 7, 1199, 10, 14),
]

conn = mysql.connector.connect(**DB)
cur = conn.cursor()
try:
    inserted = 0
    for i in range(40):
        name, category, price, discount, stock = products[i % len(products)]
        if i >= len(products):
            name = f"{name} {i // len(products) + 1}"
        cur.execute("SELECT product_id FROM products WHERE product_name=%s LIMIT 1", (name,))
        if cur.fetchone():
            continue
        image_url = (
            "https://images.unsplash.com/photo-" + PHOTO_IDS[i]
            + "?auto=format&fit=crop&w=900&q=85"
        )
        cur.execute(
            """INSERT INTO products
               (product_name, category_id, description, price, discount,
                stock_quantity, featured, image_url)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
            (name, category, "ShopSphere demonstration product.", price,
             discount, stock, int(i < 8), image_url),
        )
        inserted += 1

    admin_email = os.getenv("ADMIN_EMAIL", "admin@shopsphere.demo")
    admin_password = os.getenv("ADMIN_PASSWORD", "ChangeMe123!")
    cur.execute(
        "INSERT IGNORE INTO users(name,email,password_hash,role) VALUES(%s,%s,%s,'admin')",
        ("ShopSphere Admin", admin_email, generate_password_hash(admin_password)),
    )
    conn.commit()
    print(f"{inserted} new products seeded with individual photos.")
    print(f"Demo admin email: {admin_email}")
    print("Change ADMIN_PASSWORD before sharing or deploying.")
finally:
    cur.close()
    conn.close()
