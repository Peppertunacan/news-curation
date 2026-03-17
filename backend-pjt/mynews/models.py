import os
import json
from dotenv import load_dotenv
from django.db import models
from django.conf import settings
from django.utils import timezone
from pgvector.django import VectorField
from elasticsearch_dsl import Document, Text, Date, Keyword, DenseVector, analyzer
from elasticsearch_dsl.connections import connections

env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../.env'))
load_dotenv(dotenv_path=env_path)

connections.create_connection(hosts=[f'http://{os.getenv("DB_HOST")}:9200'])

class SafeJSONField(models.JSONField):
    def from_db_value(self, value, expression, connection):
        if isinstance(value, (dict, list)):
            return value
        if value is None:
            return None
        return json.loads(value)

class Article(models.Model):
    id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=200)
    writer = models.CharField(max_length=255)
    write_date = models.DateTimeField()
    category = models.CharField(max_length=50)
    content = models.TextField()
    url = models.CharField(max_length=200, unique=True)
    keywords = SafeJSONField(default=list)
    embedding = VectorField(dimensions=1536)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = "news_article"
        managed = False

class UserArticleInteraction(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
    )
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
    )
    liked = models.BooleanField(default=False)
    viewed = models.BooleanField(default=False)
    viewed_at = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ("user", "article")

class NewsArticleDocument(Document):
    title = Text(analyzer="korean")
    writer = Text(analyzer="korean")
    write_date = Date()
    category = Text(analyzer="korean")
    url = Keyword()
    keywords = Text(analyzer="korean")
    embedding = DenseVector(dims=1536, index=False)
    updated_at = Date()

    class Index:
        name = "news_articles"
    
    def save(self, **kwargs):
        return super().save(**kwargs)