"""
News Management System - URL Configuration Documentation
======================================================

This module documents the URL routing structure for the news management system.

URL Patterns:
------------
Main project URLs (news_project/urls.py):
- admin/: Django admin interface
- /: Redirects to news article list
- login/, logout/, register/: Authentication URLs
- dashboard/: User dashboard
- articles/: News application URLs

News application URLs (news/urls.py):
- /: Article list view
- create/: Create new article (journalists/editors only)
- <int:pk>/: Article detail view
- <int:pk>/edit/: Edit article
- <int:pk>/delete/: Delete article
- publishers/: Publisher management
- newsletters/: Newsletter management  
- social-media/: Social media dashboard
- editor/: Editor-specific views

Authentication & Authorization:
- Most views require login via @login_required decorator
- Role-based access controlled by permission functions
- Object-level permissions for article editing/deletion
"""


# Main Project URLs
urlpatterns = [
    # Admin interface
    # URL: /admin/
    # Description: Django administration interface for superusers
    # Access: Superuser only
    # Features: User management, content administration, system settings
    
    # Authentication URLs  
    # URL: /login/
    # Description: User login form
    # Template: registration/login.html
    # Features: Username/password authentication, "Remember me" option
    
    # URL: /logout/ 
    # Description: User logout
    # Redirect: Login page with logout confirmation
    
    # URL: /register/
    # Description: User registration form
    # Template: registration/register.html
    # Features: Username, email, password, role selection
    
    # Dashboard
    # URL: /dashboard/
    # Description: Role-based user dashboard
    # Template: dashboard/dashboard.html
    # Access: Authenticated users only
    # Features: Statistics, quick actions, recent activity
]


# News Application URLs
news_urlpatterns = [
    # Article Management
    # URL: /
    # View: ArticleListView
    # Description: Paginated list of articles with search and filtering
    # Access: Login required, role-based content filtering
    # Features: Search, publisher filter, status filter, pagination
    
    # URL: /create/
    # View: ArticleCreateView  
    # Description: Create new article form
    # Access: Journalists and editors only
    # Features: Rich text editor, publisher selection, draft saving
    
    # URL: /<int:pk>/
    # View: ArticleDetailView
    # Description: Detailed article view with metadata
    # Access: Role-based (readers see published only)
    # Features: Full content, author info, related articles, social sharing
    
    # URL: /<int:pk>/edit/
    # View: ArticleUpdateView
    # Description: Edit existing article
    # Access: Journalists (own articles), editors (all articles)
    # Features: Content editing, status changes (editors), validation
    
    # URL: /<int:pk>/delete/  
    # View: ArticleDeleteView
    # Description: Delete article with confirmation
    # Access: Article owner or editors
    # Features: Confirmation page, cascade deletion of related data
    
    # Publisher Management
    # URL: /publishers/
    # View: PublisherListView
    # Description: List all publishers with management options
    # Access: All authenticated users (view), editors (manage)
    # Features: Publisher directory, contact info, associated articles
    
    # URL: /publishers/create/
    # View: PublisherCreateView
    # Description: Create new publisher
    # Access: Editors only
    # Features: Publisher details, editor/journalist assignment
    
    # URL: /publishers/<int:pk>/edit/
    # View: PublisherUpdateView  
    # Description: Edit publisher details
    # Access: Editors only
    # Features: Full publisher management, user assignments
    
    # Newsletter Management
    # URL: /newsletters/
    # View: NewsletterListView
    # Description: Newsletter management interface
    # Access: Editors and assigned journalists
    # Features: Newsletter creation, subscriber management
    
    # Social Media Integration
    # URL: /social-media/
    # View: social_media_dashboard_view
    # Description: Social media management dashboard
    # Access: Editors only
    # Features: Twitter integration, auto-posting settings, analytics
    
    # URL: /social-media/post/<int:article_id>/
    # View: social_media_post_article_view
    # Description: Manually post article to social media
    # Access: Editors only
    # Features: Custom message creation, platform selection
    
    # Editor Dashboard
    # URL: /editor/
    # View: editor_dashboard_view
    # Description: Editor-specific dashboard with approval workflow
    # Access: Editors only
    # Features: Pending approvals, bulk actions, analytics
]


# API Endpoints (if using DRF)
api_urlpatterns = [
    # URL: /api/articles/
    # Description: RESTful API for articles
    # Methods: GET (list), POST (create)
    # Authentication: Token-based or session-based
    # Permissions: Role-based access
    
    # URL: /api/articles/<int:pk>/
    # Description: Individual article API endpoint  
    # Methods: GET (retrieve), PUT/PATCH (update), DELETE
    # Features: JSON serialization, nested publisher data
    
    # URL: /api/publishers/
    # Description: Publisher API endpoints
    # Features: Publisher list, creation, management via API
]


# URL Pattern Examples with Parameters
"""
Search and Filtering Examples:
/articles/?q=django                    # Search for "django"
/articles/?status=published            # Filter by published status  
/articles/?publisher=1                 # Filter by publisher ID 1
/articles/?q=news&status=published     # Combined search and filter
/articles/?page=2                      # Pagination page 2

Article Management Examples:
/articles/123/                         # View article with ID 123
/articles/123/edit/                    # Edit article 123
/articles/create/                      # Create new article

Publisher Management Examples:  
/publishers/                           # List all publishers
/publishers/create/                    # Create new publisher
/publishers/5/edit/                    # Edit publisher with ID 5

Social Media Examples:
/social-media/                         # Social media dashboard
/social-media/post/123/                # Post article 123 to social media
"""


# Security Considerations
"""
URL Security Features:
1. Authentication Required: Most URLs require login
2. Role-Based Access: URLs check user role permissions  
3. Object-Level Permissions: Users can only edit own articles
4. CSRF Protection: All forms protected against CSRF attacks
5. Input Validation: All URL parameters validated
6. SQL Injection Prevention: Using Django ORM parameterized queries

Permission Decorators Used:
- @login_required: Requires authentication
- @user_passes_test(is_journalist): Role-based access
- @require_http_methods(['POST']): HTTP method restrictions
- Custom permission classes for API endpoints
"""


# URL Naming Convention
"""
URL names follow Django conventions:
- model-action: article-list, article-detail, article-create
- app-model-action: news-article-list (if needed)
- Consistent naming enables easy URL reversing in templates
- Generic view patterns: list, detail, create, update, delete

Template URL Usage:
{% url 'article-list' %}                    # /articles/
{% url 'article-detail' article.pk %}       # /articles/123/
{% url 'article-update' article.pk %}       # /articles/123/edit/
{% url 'publisher-list' %}                  # /publishers/
{% url 'dashboard' %}                       # /dashboard/
"""