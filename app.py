from flask import Flask
import os
from flask.json.provider import DefaultJSONProvider
from flask_cors import CORS
from config import Config
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime

# Placeholder for central db
db = None

class MongoJSONProvider(DefaultJSONProvider):
    def dumps(self, obj, **kwargs):
        return super().dumps(obj, default=self.default, **kwargs)

    def default(self, obj):
        if isinstance(obj, ObjectId):
            return str(obj)
        if isinstance(obj, datetime):
            return obj.isoformat()
        return super().default(obj)

def create_app():
    global db
    app = Flask(__name__)
    app.config.from_object(Config)
    app.json_provider_class = MongoJSONProvider
    app.json = MongoJSONProvider(app)
    
    # Initialize DB connection
    client = MongoClient(Config.MONGO_URI)
    db = client[Config.DATABASE_NAME]
    
    # Expose db to blueprints
    app.db = db
    
    CORS(app)
    
    # Import routes
    from routes.views import views_bp
    from routes.api import api_bp
    
    # Register blueprints
    app.register_blueprint(views_bp)
    app.register_blueprint(api_bp, url_prefix='/api')
    
    return app

if __name__ == '__main__':
    app = create_app()
    # Read port from environment for Cloud Run
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=Config.DEBUG)
