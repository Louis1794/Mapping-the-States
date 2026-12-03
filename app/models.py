from datetime import datetime

from flask_login import UserMixin
from mongoengine import (
    CASCADE, DateTimeField, DictField, Document, EmailField, ListField,
    ReferenceField, StringField, ValidationError,
)
from werkzeug.security import check_password_hash, generate_password_hash

from app import login_manager

STATE_CODES = [
    "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA", "HI", "ID",
    "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD", "MA", "MI", "MN", "MS",
    "MO", "MT", "NE", "NV", "NH", "NJ", "NM", "NY", "NC", "ND", "OH", "OK",
    "OR", "PA", "RI", "SC", "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV",
    "WI", "WY",
]

TOPICS = [
    "healthcare", "education", "immigration", "environment", "housing",
    "economy", "gun policy", "criminal justice", "taxes", "voting rights",
]


class User(UserMixin, Document):
    username = StringField(required=True, unique=True, min_length=3, max_length=30)
    email = EmailField(required=True, unique=True)
    password_hash = StringField(required=True)
    bio = StringField(max_length=300, default="")
    home_state = StringField(choices=STATE_CODES)
    created_at = DateTimeField(default=datetime.utcnow)

    meta = {"collection": "users"}

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.username}>"


@login_manager.user_loader
def load_user(user_id):
    try:
        return User.objects(id=user_id).first()
    except ValidationError:
        return None


class Opinion(Document):
    author = ReferenceField(User, required=True, reverse_delete_rule=CASCADE)
    state_code = StringField(required=True, choices=STATE_CODES)
    topic = StringField(required=True, choices=TOPICS)
    body = StringField(required=True, min_length=10, max_length=1000)
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField()

    meta = {
        "collection": "opinions",
        "ordering": ["-created_at"],
        "indexes": ["state_code", ("state_code", "topic")],
    }


class SavedArticle(Document):
    user = ReferenceField(User, required=True, reverse_delete_rule=CASCADE)
    title = StringField(required=True, max_length=300)
    url = StringField(required=True)
    source = StringField(max_length=100)
    state_code = StringField(choices=STATE_CODES)
    topic = StringField(choices=TOPICS)
    note = StringField(max_length=500, default="")
    tags = ListField(StringField(max_length=30))
    saved_at = DateTimeField(default=datetime.utcnow)

    meta = {
        "collection": "saved_articles",
        "ordering": ["-saved_at"],
        # a user can't bookmark the same article twice
        "indexes": [{"fields": ["user", "url"], "unique": True}],
    }


class ArticleCache(Document):
    """Cached API responses. Mongo deletes docs ~1 hour after fetched_at."""
    cache_key = StringField(required=True, unique=True)  # e.g. "TX:healthcare:newest"
    articles = ListField(DictField())
    fetched_at = DateTimeField(default=datetime.utcnow)

    meta = {
        "collection": "article_cache",
        "indexes": [{"fields": ["fetched_at"], "expireAfterSeconds": 3600}],
    }