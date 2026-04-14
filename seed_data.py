import random
import datetime
from faker import Faker
from pymongo import MongoClient
import sys
from config import Config

def seed_database():
    print(f"Connecting to MongoDB at {Config.MONGO_URI}...")
    try:
        client = MongoClient(Config.MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
    except Exception as e:
        print(f"Failed to connect to MongoDB: {e}")
        sys.exit(1)

    db = client[Config.DATABASE_NAME]
    fake = Faker()
    
    print(f"Using database: {Config.DATABASE_NAME}")

    # Drop existing collections if any
    collections = ['users', 'products', 'orders', 'reviews', 'activity_logs']
    for col in collections:
        db[col].drop()
        print(f"Dropped collection '{col}'")

    print("\nStarting data generation...")

    # --- 1. Users (1,000) ---
    print("Generating 1,000 Users...")
    users_data = []
    for _ in range(1000):
        users_data.append({
            "name": fake.name(),
            "email": fake.unique.email(),
            "location": {
                "city": fake.city(),
                "state": fake.state(),
                "country": fake.country()
            },
            "signup_date": fake.date_time_between(start_date="-2y", end_date="now"),
            "preferences": {
                "newsletter": fake.boolean(chance_of_getting_true=40),
                "theme": random.choice(["dark", "light", "system"])
            }
        })
    users_col = db['users']
    users_result = users_col.insert_many(users_data)
    user_ids = users_result.inserted_ids

    # --- 2. Products (500) ---
    print("Generating 500 Products...")
    categories = ["Electronics", "Clothing", "Home & Kitchen", "Books", "Sports"]
    products_data = []
    for _ in range(500):
        category = random.choice(categories)
        products_data.append({
            "name": fake.catch_phrase(),
            "category": category,
            "price": round(random.uniform(10.0, 1000.0), 2),
            "variants": [fake.word() for _ in range(random.randint(1, 3))],
            "tags": [fake.word() for _ in range(random.randint(2, 5))],
            "inventory": random.randint(0, 500),
            "created_at": fake.date_time_between(start_date="-3y", end_date="-1y")
        })
    products_col = db['products']
    products_result = products_col.insert_many(products_data)
    product_ids = products_result.inserted_ids

    # --- 3. Orders (5,000) ---
    print("Generating 5,000 Orders...")
    orders_data = []
    statuses = ["pending", "shipped", "delivered", "returned", "cancelled"]
    payment_methods = ["Credit Card", "PayPal", "Crypto", "Bank Transfer"]
    for _ in range(5000):
        num_items = random.randint(1, 5)
        items = []
        total = 0
        for _ in range(num_items):
            prod_id = random.choice(product_ids)
            # Find price roughly. We will just random price here to save time instead of querying back
            price = round(random.uniform(10.0, 500.0), 2)
            qty = random.randint(1, 3)
            items.append({"product_id": prod_id, "quantity": qty, "price_at_purchase": price})
            total += price * qty
            
        orders_data.append({
            "customer_id": random.choice(user_ids),
            "items": items,
            "total": round(total, 2),
            "status": random.choices(statuses, weights=[10, 20, 60, 5, 5])[0],
            "shipping_address": {
                "street": fake.street_address(),
                "city": fake.city(),
                "zip": fake.zipcode()
            },
            "payment_method": random.choice(payment_methods),
            "timestamp": fake.date_time_between(start_date="-1y", end_date="now")
        })
    db['orders'].insert_many(orders_data)

    # --- 4. Reviews (3,000) ---
    print("Generating 3,000 Reviews...")
    reviews_data = []
    for _ in range(3000):
        # Generate some good and some bad text based on rating
        rating = random.choices([1, 2, 3, 4, 5], weights=[5, 5, 10, 30, 50])[0]
        if rating >= 4:
            text = fake.paragraph(nb_sentences=3) + " " + random.choice(["Great!", "Awesome product.", "Highly recommended.", "Love it."])
        else:
            text = fake.paragraph(nb_sentences=3) + " " + random.choice(["Terrible.", "Do not buy.", "Broken.", "Waste of money."])
            
        reviews_data.append({
            "product_id": random.choice(product_ids),
            "user_id": random.choice(user_ids),
            "rating": rating,
            "review_text": text,
            "helpful_votes": random.randint(0, 50),
            "timestamp": fake.date_time_between(start_date="-1y", end_date="now")
        })
    db['reviews'].insert_many(reviews_data)

    # --- 5. Activity Logs (5,000) ---
    print("Generating 5,000 Activity Logs...")
    activity_data = []
    actions = ["view_item", "add_to_cart", "login", "checkout", "search"]
    devices = ["mobile", "desktop", "tablet"]
    for _ in range(5000):
        activity_data.append({
            "user_id": random.choice(user_ids),
            "action": random.choice(actions),
            "page": fake.uri_path(),
            "device": random.choice(devices),
            "ip": fake.ipv4(),
            "timestamp": fake.date_time_between(start_date="-30d", end_date="now"),
            "session_data": {
                "duration_seconds": random.randint(10, 600)
            }
        })
    db['activity_logs'].insert_many(activity_data)

    print("\nData generation complete!")
    print(f"Seeded Database: {Config.DATABASE_NAME}")

if __name__ == "__main__":
    seed_database()
