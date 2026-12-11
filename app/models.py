from datetime import datetime

from flask_login import UserMixin
from mongoengine import (
    CASCADE, DateTimeField, DictField, Document, EmailField, ListField,
    ReferenceField, StringField, ValidationError,
)
from werkzeug.security import check_password_hash, generate_password_hash

from app import login_manager
from app.states import STATE_CODES, TOPICS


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
        "indexes": [{"fields": ["user", "url"], "unique": True}],
    }


class ArticleCache(Document):
    """Cached API responses. Mongo's TTL index removes docs ~1 hour after fetched_at."""
    cache_key = StringField(required=True, unique=True)
    articles = ListField(DictField())
    fetched_at = DateTimeField(default=datetime.utcnow)

    meta = {
        "collection": "article_cache",
        "indexes": [{"fields": ["fetched_at"], "expireAfterSeconds": 3600}],
    }
