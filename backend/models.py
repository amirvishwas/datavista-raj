import os
from datetime import datetime
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from bson.objectid import ObjectId


MONGO_URI = os.environ.get('MONGO_URI', 'mongodb://localhost:27017/')
client = MongoClient(MONGO_URI)
db = client.datavista_db

# Collections
users_collection = db.users
reports_collection = db.reports

class User(UserMixin):
    def __init__(self, user_dict):
        self.id = str(user_dict['_id'])
        self.username = user_dict['username']
        self.email = user_dict.get('email', '')
        self.password_hash = user_dict['password_hash']
        self.created_at = user_dict.get('created_at', datetime.utcnow())

    @staticmethod
    def get_by_id(user_id):
        try:
            user_dict = users_collection.find_one({'_id': ObjectId(user_id)})
            if user_dict:
                return User(user_dict)
        except Exception:
            return None
        return None

    @staticmethod
    def get_by_username(username):
        user_dict = users_collection.find_one({'username': username})
        if user_dict:
            return User(user_dict)
        return None

    @staticmethod
    def create(username, email, password):
        # Check if user already exists
        if users_collection.find_one({'username': username}):
            return None
            
        password_hash = generate_password_hash(password)
        new_user = {
            'username': username,
            'email': email,
            'password_hash': password_hash,
            'created_at': datetime.utcnow()
        }
        result = users_collection.insert_one(new_user)
        new_user['_id'] = result.inserted_id
        return User(new_user)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class ReportModel:
    @staticmethod
    def create(user_id, title, subtitle, file_path, chart_dir):
        report = {
            'user_id': str(user_id),
            'title': title,
            'subtitle': subtitle,
            'file_path': file_path,
            'chart_dir': chart_dir,
            'created_at': datetime.utcnow()
        }
        result = reports_collection.insert_one(report)
        return str(result.inserted_id)

    @staticmethod
    def get_by_user(user_id):
        # Sort by newest first
        reports = list(reports_collection.find({'user_id': str(user_id)}).sort('created_at', -1))
        # Convert ObjectId to string for JSON serialization
        for r in reports:
            r['_id'] = str(r['_id'])
            r['created_at'] = r['created_at'].isoformat()
        return reports
