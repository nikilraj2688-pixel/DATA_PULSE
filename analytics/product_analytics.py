class ProductAnalytics:
    def __init__(self, db):
        self.db = db

    def get_category_performance(self):
        # Join orders with products to get revenue by category
        pipeline = [
            {"$unwind": "$items"},
            {"$lookup": {
                "from": "products",
                "localField": "items.product_id",
                "foreignField": "_id",
                "as": "product_info"
            }},
            {"$unwind": "$product_info"},
            {"$group": {
                "_id": "$product_info.category",
                "revenue": {"$sum": {"$multiply": ["$items.quantity", "$items.price_at_purchase"]}},
                "items_sold": {"$sum": "$items.quantity"}
            }},
            {"$sort": {"revenue": -1}}
        ]
        return list(self.db.orders.aggregate(pipeline))

    def get_inventory_status(self):
        pipeline = [
            {"$group": {
                "_id": "$category",
                "total_inventory": {"$sum": "$inventory"},
                "avg_inventory": {"$avg": "$inventory"}
            }}
        ]
        return list(self.db.products.aggregate(pipeline))
