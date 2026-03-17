from rest_framework import serializers
from .models import Article, UserArticleInteraction

class ArticleListSerializer(serializers.ModelSerializer):
    keywords = serializers.JSONField()
    user_liked = serializers.SerializerMethodField()
    like_count = serializers.SerializerMethodField()
    view_count = serializers.SerializerMethodField()  # ★ 추가

    class Meta:
        model = Article
        fields = ('id', 'title', 'writer', 'write_date', 'category', 'content', 'url', 'keywords', 'user_liked', 'like_count', 'view_count')
    
    def get_user_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.userarticleinteraction_set.filter(user=request.user, liked=True).exists()
        return False

    def get_like_count(self, obj):
        return obj.userarticleinteraction_set.filter(liked=True).count()

    def get_view_count(self, obj):
        return obj.userarticleinteraction_set.filter(viewed=True).count()


class ArticleDetailSerializer(serializers.ModelSerializer):
    keywords = serializers.JSONField()
    user_liked = serializers.SerializerMethodField()
    like_count = serializers.SerializerMethodField()

    class Meta:
        model = Article
        fields = ('id', 'keywords', 'title', 'writer', 'write_date', 'category', 'content', 'url', 'user_liked', 'like_count')

    def get_user_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.userarticleinteraction_set.filter(user=request.user, liked=True).exists()
        return False

    def get_like_count(self, obj):
        return obj.userarticleinteraction_set.filter(liked=True).count()

class RelatedArticleSerializer(serializers.ModelSerializer):
    user_liked = serializers.SerializerMethodField()
    class Meta:
        model = Article
        fields = ['id', 'title', 'writer', 'write_date', 'user_liked']
    def get_user_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.userarticleinteraction_set.filter(user=request.user, liked=True).exists()
        return False

class FavoriteArticleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Article
        fields = ['id', 'title', 'writer', 'write_date']

class DashboardSerializer(serializers.Serializer):
    category_count = serializers.DictField(child=serializers.IntegerField())
    keyword_count = serializers.DictField(child=serializers.IntegerField())
    read_per_day = serializers.DictField(child=serializers.IntegerField())
    favorite_articles = FavoriteArticleSerializer(many=True)