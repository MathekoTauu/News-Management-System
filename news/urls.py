from django.urls import path
from . import views
from .api_views import (
    SubscriptionBasedArticleListAPIView, NewsletterSubscriptionAPIView,
    PublisherAPIView, JournalistAPIView, SubscriptionManagementAPIView,
    # Legacy views for backward compatibility
    ArticleListAPIView, NewsletterListAPIView
)
from .views import (
    newsletter_list_view, NewsletterCreateView, newsletter_subscribe_view,
    editor_dashboard_view, approve_article_view, reject_article_view, publish_article_view
)

urlpatterns = [
    # Article routes
    path('', views.ArticleListView.as_view(), name='article-list'),
    path('<int:pk>/', views.ArticleDetailView.as_view(), name='article-detail'),
    path('create/', views.ArticleCreateView.as_view(), name='article-create'),
    path('<int:pk>/edit/', views.ArticleUpdateView.as_view(), name='article-update'),
    path('<int:pk>/delete/', views.ArticleDeleteView.as_view(), name='article-delete'),
    
    # Enhanced API endpoints
    path('api/v2/articles/', SubscriptionBasedArticleListAPIView.as_view(), name='api-v2-article-list'),
    path('api/v2/newsletters/', NewsletterSubscriptionAPIView.as_view(), name='api-v2-newsletter-list'),
    path('api/v2/publishers/', PublisherAPIView.as_view(), name='api-v2-publisher-list'),
    path('api/v2/journalists/', JournalistAPIView.as_view(), name='api-v2-journalist-list'),
    path('api/v2/subscriptions/', SubscriptionManagementAPIView.as_view(), name='api-v2-subscription-management'),
    
    # Legacy API endpoints (v1)
    path('api/articles/', ArticleListAPIView.as_view(), name='api-article-list'),
    path('api/newsletters/', NewsletterListAPIView.as_view(), name='api-newsletter-list'),
    
    # Newsletter routes
    path('newsletters/', newsletter_list_view, name='newsletter-list'),
    path('newsletters/create/', NewsletterCreateView.as_view(), name='newsletter-create'),
    path('newsletters/<int:pk>/edit/', views.NewsletterUpdateView.as_view(), name='newsletter-update'),
    path('newsletters/<int:pk>/delete/', views.NewsletterDeleteView.as_view(), name='newsletter-delete'),
    path('newsletters/<int:pk>/subscribe/', newsletter_subscribe_view, name='newsletter-subscribe'),
    
    # Editor routes
    path('editor/', editor_dashboard_view, name='editor-dashboard'),
    path('editor/approve/<int:article_id>/', approve_article_view, name='approve-article'),
    path('editor/reject/<int:article_id>/', reject_article_view, name='reject-article'),
    path('editor/publish/<int:article_id>/', publish_article_view, name='publish-article'),
    
    # Publisher routes
    path('publishers/', views.PublisherListView.as_view(), name='publisher-list'),
    path('publishers/create/', views.PublisherCreateView.as_view(), name='publisher-create'),
    path('publishers/<int:pk>/edit/', views.PublisherUpdateView.as_view(), name='publisher-update'),
    path('publishers/<int:pk>/delete/', views.PublisherDeleteView.as_view(), name='publisher-delete'),
    
    # Social Media routes
    path('social-media/', views.social_media_dashboard_view, name='social-media-dashboard'),
    path('social-media/post/<int:article_id>/', views.social_media_post_article_view, name='social-media-post-article'),
]