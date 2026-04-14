from datetime import datetime, timedelta

class UserAnalytics:
    def __init__(self, db):
        self.db = db

    def get_user_growth(self):
        pipeline = [
            {"$project": {
                "year_month": {"$dateToString": {"format": "%Y-%m", "date": "$signup_date"}}
            }},
            {"$group": {
                "_id": "$year_month",
                "new_users": {"$sum": 1}
            }},
            {"$sort": {"_id": 1}}
        ]
        return list(self.db.users.aggregate(pipeline))

    def get_geographic_distribution(self):
        pipeline = [
            {"$group": {
                "_id": "$location.country",
                "count": {"$sum": 1}
            }},
            {"$sort": {"count": -1}},
            {"$limit": 10}
        ]
        return list(self.db.users.aggregate(pipeline))

    def get_recent_activity(self, limit=10):
        pipeline = [
            {"$sort": {"timestamp": -1}},
            {"$limit": limit},
            {"$lookup": {
                "from": "users",
                "localField": "user_id",
                "foreignField": "_id",
                "as": "user_info"
            }},
            {"$project": {
                "_id": 0,
                "action": 1,
                "page": 1,
                "timestamp": 1,
                "device": 1,
                "user_name": {"$arrayElemAt": ["$user_info.name", 0]}
            }}
        ]
        return list(self.db.activity_logs.aggregate(pipeline))
