"""
News Management System - Core Models Documentation
================================================

This module contains the core models for the Django News Management System.

Classes:
--------
CustomUser: Extended user model with role-based authentication
"""

from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """
    Custom User model extending Django's AbstractUser.
    
    Provides role-based authentication for the news management system.
    Supports three user roles: reader, journalist, and editor.
    
    Attributes:
        role (str): User role that determines permissions and access levels.
                   Choices: 'reader', 'journalist', 'editor'
        subscribed_publishers (ManyToMany): Publishers the user follows
        subscribed_journalists (ManyToMany): Journalists the user follows
        
    Methods:
        get_role_display(): Returns human-readable role name
        clean(): Validates model data before saving
        save(): Custom save method with validation
        
    Role Permissions:
        - Reader: Can view published articles, subscribe to publishers/journalists
        - Journalist: Can create, edit own articles, submit for approval
        - Editor: Can approve/reject articles, manage publishers, full CRUD access
        
    Example Usage:
        # Create a new journalist
        user = CustomUser.objects.create_user(
            username='john_doe',
            email='john@example.com',
            password='secure_password',
            role='journalist'
        )
        
        # Check user permissions
        if user.role == 'journalist':
            # User can create articles
            pass
            
        # Subscribe to a publisher
        publisher = Publisher.objects.get(name='Tech News')
        user.subscribed_publishers.add(publisher)
    """
    pass


def is_journalist(user):
    """
    Check if the authenticated user has journalist role.
    
    This function is used as a permission check throughout the application
    to determine if a user can perform journalist-specific actions like
    creating and editing articles.
    
    Args:
        user (CustomUser): The user instance to check
        
    Returns:
        bool: True if user is authenticated and has 'journalist' role,
              False otherwise
        
    Example:
        @user_passes_test(is_journalist)
        def create_article_view(request):
            # Only journalists can access this view
            pass
            
        # Or in templates:
        {% if user|is_journalist %}
            <a href="{% url 'create_article' %}">Create Article</a>
        {% endif %}
    """
    return user.is_authenticated and user.role == 'journalist'


def is_editor(user):
    """
    Check if the authenticated user has editor role.
    
    Editors have elevated permissions including article approval,
    publisher management, and full system oversight.
    
    Args:
        user (CustomUser): The user instance to check
        
    Returns:
        bool: True if user is authenticated and has 'editor' role,
              False otherwise
              
    Example:
        @user_passes_test(is_editor)
        def approve_article_view(request, article_id):
            # Only editors can approve articles
            article = get_object_or_404(Article, id=article_id)
            article.status = 'approved'
            article.save()
    """
    return user.is_authenticated and user.role == 'editor'


class ArticleListView:
    """
    Display paginated list of articles with filtering and role-based access.
    
    This view handles the main article listing functionality with support for:
    - Role-based filtering (readers see only published, journalists see own + published)
    - Search functionality across title and content
    - Publisher filtering
    - Status filtering for editors
    - Pagination
    
    Template: news/article_list.html
    Context Variables:
        articles: Paginated article queryset
        search_query: Current search term
        publishers: Available publishers for filtering
        status_filter: Current status filter
        publisher_filter: Current publisher filter
        
    Permissions:
        - Unauthenticated users: Redirected to login
        - Readers: See published articles only
        - Journalists: See own articles + published articles
        - Editors: See all articles with management options
        
    URL Parameters:
        q: Search query string
        status: Filter by article status
        publisher: Filter by publisher ID
        page: Pagination page number
        
    Example URLs:
        /articles/                          # All articles for user's role
        /articles/?q=django                 # Search for "django"
        /articles/?status=published         # Filter by published status
        /articles/?publisher=1              # Filter by publisher ID 1
        /articles/?page=2                   # Page 2 of results
    """
    pass


class ArticleDetailView:
    """
    Display detailed view of a single article with role-based access control.
    
    This view shows the full article content along with metadata, author info,
    and related articles. Access is controlled based on user role and article status.
    
    Template: news/article_detail.html
    Context Variables:
        article: The article instance
        related_articles: Similar articles (by publisher/author)
        can_share: Whether article can be shared socially
        
    Access Rules:
        - Unauthenticated users: Published articles only
        - Readers: Published articles only  
        - Journalists: Own articles + published articles
        - Editors: All articles regardless of status
        
    Features:
        - Social sharing buttons for published articles
        - Author information sidebar
        - Related articles suggestions
        - Edit/manage buttons for authorized users
        
    Example:
        # URL: /articles/123/
        # Shows article with ID 123 if user has permission
    """
    pass