from datetime import datetime, timedelta

class SalesAnalytics:
    def __init__(self, db):
        self.db = db

    def get_summary_metrics(self):
        total_revenue_pipeline = [
            {"$group": {"_id": None, "total": {"$sum": "$total"}}}
        ]
        revenue_result = list(self.db.orders.aggregate(total_revenue_pipeline))
        total_revenue = revenue_result[0]["total"] if revenue_result else 0

        total_orders = self.db.orders.count_documents({})
        total_users = self.db.users.count_documents({})
        
        avg_rating_pipeline = [
            {"$group": {"_id": None, "avg": {"$avg": "$rating"}}}
        ]
        rating_result = list(self.db.reviews.aggregate(avg_rating_pipeline))
        avg_rating = rating_result[0]["avg"] if rating_result else 0

        return {
            "total_revenue": round(total_revenue, 2),
            "total_orders": total_orders,
            "total_users": total_users,
            "avg_rating": round(avg_rating, 1)
        }

    def get_revenue_trends(self, days=30):
        start_date = datetime.now() - timedelta(days=days)
        pipeline = [
            {"$match": {"timestamp": {"$gte": start_date}}},
            {"$project": {
                "date": {"$dateToString": {"format": "%Y-%m-%d", "date": "$timestamp"}},
                "total": 1
            }},
            {"$group": {
                "_id": "$date",
                "daily_revenue": {"$sum": "$total"}
            }},
            {"$sort": {"_id": 1}}
        ]
        return list(self.db.orders.aggregate(pipeline))

    def get_order_status_distribution(self):
        pipeline = [
            {"$group": {"_id": "$status", "count": {"$sum": 1}}}
        ]
        return list(self.db.orders.aggregate(pipeline))
