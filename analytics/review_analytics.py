from textblob import TextBlob

class ReviewAnalytics:
    def __init__(self, db):
        self.db = db

    def get_rating_distribution(self):
        pipeline = [
            {"$group": {"_id": "$rating", "count": {"$sum": 1}}},
            {"$sort": {"_id": -1}}
        ]
        return list(self.db.reviews.aggregate(pipeline))

    def get_sentiment_analysis(self, limit=1000):
        # We fetch recent reviews and analyze sentiment text
        reviews = self.db.reviews.find({}, {"review_text": 1}).sort("timestamp", -1).limit(limit)
        
        positive = 0
        neutral = 0
        negative = 0
        
        for rev in reviews:
            text = rev.get("review_text", "")
            if not text: continue
            
            blob = TextBlob(text)
            polarity = blob.sentiment.polarity
            
            if polarity > 0.1:
                positive += 1
            elif polarity < -0.1:
                negative += 1
            else:
                neutral += 1
                
        return {
            "positive": positive,
            "neutral": neutral,
            "negative": negative
        }
        
    def get_recent_reviews(self, limit=5):
        pipeline = [
            {"$sort": {"timestamp": -1}},
            {"$limit": limit},
            {"$lookup": {
                "from": "users",
                "localField": "user_id",
                "foreignField": "_id",
                "as": "user"
            }},
            {"$lookup": {
                "from": "products",
                "localField": "product_id",
                "foreignField": "_id",
                "as": "product"
            }},
            {"$project": {
                "_id": 0,
                "rating": 1,
                "review_text": 1,
                "timestamp": 1,
                "user_name": {"$arrayElemAt": ["$user.name", 0]},
                "product_name": {"$arrayElemAt": ["$product.name", 0]}
            }}
        ]
        return list(self.db.reviews.aggregate(pipeline))
