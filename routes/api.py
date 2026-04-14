from flask import Blueprint, jsonify, request, current_app
from pymongo import MongoClient
from config import Config
from analytics.sales_analytics import SalesAnalytics
from analytics.review_analytics import ReviewAnalytics
from analytics.product_analytics import ProductAnalytics
from analytics.user_analytics import UserAnalytics

api_bp = Blueprint('api', __name__)

# Helper to get db instance
def get_db():
    return current_app.db

@api_bp.route('/dashboard/summary', methods=['GET'])
def get_summary():
    db = get_db()
    sales = SalesAnalytics(db)
    return jsonify(sales.get_summary_metrics())

@api_bp.route('/analytics/sales', methods=['GET'])
def get_sales():
    db = get_db()
    sales = SalesAnalytics(db)
    days = int(request.args.get('days', 30))
    return jsonify({
        "trends": sales.get_revenue_trends(days),
        "status_distribution": sales.get_order_status_distribution()
    })

@api_bp.route('/analytics/reviews', methods=['GET'])
def get_reviews():
    db = get_db()
    reviews = ReviewAnalytics(db)
    return jsonify({
        "sentiment": reviews.get_sentiment_analysis(),
        "ratings": reviews.get_rating_distribution(),
        "recent": reviews.get_recent_reviews()
    })

@api_bp.route('/analytics/products', methods=['GET'])
def get_products():
    db = get_db()
    products = ProductAnalytics(db)
    return jsonify({
        "categories": products.get_category_performance(),
        "inventory": products.get_inventory_status()
    })

@api_bp.route('/analytics/users', methods=['GET'])
def get_users():
    db = get_db()
    users = UserAnalytics(db)
    return jsonify({
        "growth": users.get_user_growth(),
        "geography": users.get_geographic_distribution(),
        "activity": users.get_recent_activity()
    })

@api_bp.route('/data/collections', methods=['GET'])
def list_collections():
    db = get_db()
    collections = db.list_collection_names()
    stats = []
    for col in collections:
        stats.append({
            "name": col,
            "count": db[col].count_documents({})
        })
    return jsonify(stats)

@api_bp.route('/data/explore', methods=['POST'])
def explore_data():
    db = get_db()
    data = request.json
    collection = data.get('collection')
    limit = int(data.get('limit', 10))
    query = data.get('query', {})
    
    if not collection or collection not in db.list_collection_names():
        return jsonify({"error": "Invalid collection"}), 400
        
    try:
        results = list(db[collection].find(query).limit(limit))
        # Convert ObjectId and datetimes to string for JSON serialization
        for res in results:
            res['_id'] = str(res['_id'])
            for key, val in res.items():
                if hasattr(val, 'isoformat'):
                    res[key] = val.isoformat()
        return jsonify({"results": results, "count": len(results)})
    except Exception as e:
        return jsonify({"error": str(e)}), 400
