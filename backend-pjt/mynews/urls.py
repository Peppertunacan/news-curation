from django.urls import path
from . import views

urlpatterns = [
    # /news/
    path('news_list/', views.article_list),
    path('<int:article_pk>/', views.article_detail),
    path('related_articles/', views.related_articles),
    path('recommend/', views.recommend),
    # /api/
    path('user/', views.user_info),
    path('articles/view/', views.record_view, name='record_view'),
    path('articles/like/', views.toggle_like, name='toggle_like'),
    path('dashboard/', views.dashboard_view),
    path("search/", views.search_articles),
    path("autocomplete/", views.autocomplete_articles),
    path("chatbot/", views.chatbot),
    path("chatbot/reset/<int:article_id>/", views.chatbot_reset)
]