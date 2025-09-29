
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils.decorators import method_decorator
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.urls import reverse_lazy
from django.contrib import messages
from django import forms
from .models import Article, Publisher, Newsletter
from django.shortcuts import get_object_or_404, redirect, render
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.db import models
from django.db.models import Q
from core.models import CustomUser
from core.error_handling import (
    ErrorHandler, safe_execute, database_transaction_handler,
    monitor_performance, require_permissions, SecurityValidator,
    ResponseBuilder, ValidationHelper
)
from django.conf import settings
import json

# Constants for error messages
ARTICLE_NOT_FOUND_ERROR = 'Article not found.'
PERMISSION_DENIED_ERROR = 'Permission denied.'
INVALID_REQUEST_ERROR = 'Invalid request.'


# ...existing code...


# ...existing code...

def is_journalist(user):
    return user.is_authenticated and user.role == 'journalist'

def is_editor(user):
    return user.is_authenticated and user.role == 'editor'

def is_journalist_or_editor(user):
    """Check if user is journalist or editor."""
    return user.is_authenticated and user.role in ['journalist', 'editor']

def is_editor_or_admin(user):
    """Check if user is editor or administrator."""
    return user.is_authenticated and user.role in ['editor', 'administrator']

@login_required
def newsletter_list_view(request):
    newsletters = Newsletter.objects.all()
    return render(request, 'news/newsletter_list.html', {'newsletters': newsletters})

@method_decorator(user_passes_test(is_journalist), name='dispatch')
class NewsletterCreateView(CreateView):
    model = Newsletter
    template_name = 'news/newsletter_form.html'
    fields = ['title', 'content', 'publisher']
    success_url = reverse_lazy('newsletter-list')
    
    def form_valid(self, form):
        form.instance.journalist = self.request.user
        messages.success(self.request, 'Newsletter created successfully!')
        return super().form_valid(form)

@method_decorator(user_passes_test(is_journalist_or_editor), name='dispatch')
class NewsletterUpdateView(UpdateView):
    model = Newsletter
    template_name = 'news/newsletter_form.html'
    fields = ['title', 'content', 'publisher']
    success_url = reverse_lazy('newsletter-list')
    
    def get_queryset(self):
        """Journalists can only edit their own newsletters, editors can edit any"""
        if self.request.user.role == 'journalist':
            return Newsletter.objects.filter(journalist=self.request.user)
        return Newsletter.objects.all()
    
    def form_valid(self, form):
        messages.success(self.request, 'Newsletter updated successfully!')
        return super().form_valid(form)

@method_decorator(user_passes_test(is_journalist_or_editor), name='dispatch')
class NewsletterDeleteView(DeleteView):
    model = Newsletter
    template_name = 'news/newsletter_confirm_delete.html'
    success_url = reverse_lazy('newsletter-list')
    
    def get_queryset(self):
        """Journalists can only delete their own newsletters, editors can delete any"""
        if self.request.user.role == 'journalist':
            return Newsletter.objects.filter(journalist=self.request.user)
        return Newsletter.objects.all()
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Newsletter deleted successfully!')
        return super().delete(request, *args, **kwargs)


# ====== NEWSLETTER SUBSCRIPTION VIEW ======

@login_required
def newsletter_subscribe_view(request, pk):
    newsletter = get_object_or_404(Newsletter, pk=pk)
    if request.method == 'POST':
        newsletter.subscribers.add(request.user)
        messages.success(request, 'Subscribed to newsletter!')
        return redirect('newsletter-list')
    return redirect('newsletter-list')
from django.shortcuts import render

@login_required
def profile_view(request):
    user = request.user
    context = {'user': user}
    return render(request, 'dashboard/profile.html', context)

@login_required
def dashboard_view(request):
    user = request.user
    total_articles = Article.objects.count()
    publisher_count = user.subscribed_publishers.count() if hasattr(user, 'subscribed_publishers') else 0
    journalist_count = user.subscribed_journalists.count() if hasattr(user, 'subscribed_journalists') else 0
    recent_articles = Article.objects.order_by('-created_at')[:5]
    
    # Additional context for journalists
    user_draft_count = 0
    user_submitted_count = 0
    user_published_count = 0
    
    if user.role == 'journalist':
        user_articles = Article.objects.filter(journalist=user)
        user_draft_count = user_articles.filter(status='draft').count()
        user_submitted_count = user_articles.filter(status='submitted').count()
        user_published_count = user_articles.filter(status='published').count()
    
    context = {
        'user': user,
        'total_articles': total_articles,
        'publisher_count': publisher_count,
        'journalist_count': journalist_count,
        'recent_articles': recent_articles,
        'user_draft_count': user_draft_count,
        'user_submitted_count': user_submitted_count,
        'user_published_count': user_published_count,
    }
    return render(request, 'dashboard/dashboard.html', context)

def is_journalist(user):
    return user.is_authenticated and user.role == 'journalist'

def is_editor(user):
    return user.is_authenticated and user.role == 'editor'

@method_decorator(login_required, name='dispatch')
class ArticleListView(ListView):
    model = Article
    template_name = 'news/article_list.html'
    context_object_name = 'articles'

    def get_queryset(self):
        user = self.request.user
        
        # Default queryset for readers - show approved and published articles
        if user.role == 'reader':
            queryset = Article.objects.filter(status__in=['approved', 'published'])
        # Editors can see all articles including drafts
        elif user.role == 'editor':
            queryset = Article.objects.all()
        # Journalists can see their own articles regardless of status + approved/published articles
        elif user.role == 'journalist':
            queryset = Article.objects.filter(
                Q(journalist=user) | Q(status__in=['approved', 'published'])
            ).distinct()
        else:
            # Default fallback - show approved and published articles
            queryset = Article.objects.filter(status__in=['approved', 'published'])

        # Search and filter
        search_query = self.request.GET.get('q', '')
        status_filter = self.request.GET.get('status', '')
        publisher_filter = self.request.GET.get('publisher', '')

        if search_query:
            queryset = queryset.filter(title__icontains=search_query)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        if publisher_filter:
            queryset = queryset.filter(publisher__id=publisher_filter)

        return queryset.select_related('journalist', 'publisher').order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('q', '')
        context['status_filter'] = self.request.GET.get('status', '')
        context['publisher_filter'] = self.request.GET.get('publisher', '')
        context['publishers'] = Publisher.objects.all()
        
        # Add debug information
        user = self.request.user
        context['user_role'] = user.role
        context['total_articles'] = Article.objects.count()
        context['approved_articles'] = Article.objects.filter(status='approved').count()
        context['published_articles'] = Article.objects.filter(status='published').count()
        
        return context

class ArticleDetailView(DetailView):
    model = Article
    template_name = 'news/article_detail.html'
    context_object_name = 'article'
    
    def get_queryset(self):
        """Allow access to published articles for everyone, other statuses need authentication"""
        queryset = Article.objects.select_related('journalist', 'publisher')
        
        # If user is not authenticated, only show published articles
        if not self.request.user.is_authenticated:
            return queryset.filter(status='published')
        
        user = self.request.user
        
        # Readers can only see published articles
        if user.role == 'reader':
            return queryset.filter(status='published')
        # Editors can see all articles
        elif user.role == 'editor':
            return queryset
        # Journalists can see their own articles + published articles
        elif user.role == 'journalist':
            return queryset.filter(
                Q(journalist=user) | Q(status='published')
            ).distinct()
        # Administrators can see all
        elif user.role == 'administrator':
            return queryset
        else:
            # Default - only published articles
            return queryset.filter(status='published')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        article = self.object
        
        # Add related articles from same publisher
        context['related_articles'] = Article.objects.filter(
            publisher=article.publisher,
            status='published'
        ).exclude(id=article.id)[:3]
        
        # Add social sharing data
        context['can_share'] = article.status == 'published'
        
        return context

@method_decorator(user_passes_test(is_journalist), name='dispatch')
class ArticleCreateView(CreateView):
    model = Article
    template_name = 'news/article_form.html'
    fields = ['title', 'content', 'publisher']
    success_url = reverse_lazy('article-list')
    
    def form_valid(self, form):
        form.instance.journalist = self.request.user
        form.instance.status = 'draft'
        messages.success(self.request, 'Article created successfully!')
        return super().form_valid(form)

@method_decorator(user_passes_test(is_journalist_or_editor), name='dispatch')
class ArticleUpdateView(UpdateView):
    model = Article
    template_name = 'news/article_form.html'
    fields = ['title', 'content', 'publisher']
    success_url = reverse_lazy('article-list')
    
    def get_queryset(self):
        """Journalists can only edit their own articles, editors can edit any"""
        if self.request.user.role == 'journalist':
            return Article.objects.filter(journalist=self.request.user)
        return Article.objects.all()
    
    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        if self.request.user.role == 'editor':
            # Editors can also change status
            form.fields['status'] = forms.ChoiceField(
                choices=Article.STATUS_CHOICES,
                initial=self.object.status
            )
        return form
    
    def form_valid(self, form):
        # If journalist is editing, keep status as draft unless submitting
        if self.request.user.role == 'journalist' and 'submit' in self.request.POST:
            form.instance.status = 'submitted'
            messages.success(self.request, 'Article updated and submitted for review!')
        else:
            messages.success(self.request, 'Article updated successfully!')
        return super().form_valid(form)

@method_decorator(user_passes_test(is_journalist_or_editor), name='dispatch')
class ArticleDeleteView(DeleteView):
    model = Article
    template_name = 'news/article_confirm_delete.html'
    success_url = reverse_lazy('article-list')
    
    def get_queryset(self):
        """Journalists can only delete their own drafts, editors can delete any unpublished"""
        if self.request.user.role == 'journalist':
            return Article.objects.filter(journalist=self.request.user, status='draft')
        # Editors can delete any article that's not published
        return Article.objects.exclude(status='published')
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Article deleted successfully!')
        return super().delete(request, *args, **kwargs)


# ====== EDITOR DASHBOARD AND APPROVAL SYSTEM ======

@user_passes_test(is_editor)
def editor_dashboard_view(request):
    """
    Editor dashboard with article approval functionality.
    Shows statistics and articles requiring review.
    """
    # Get filter parameters
    status_filter = request.GET.get('status', '')
    journalist_filter = request.GET.get('journalist', '')
    publisher_filter = request.GET.get('publisher', '')
    
    # Base queryset
    articles = Article.objects.select_related('journalist', 'publisher', 'approved_by').all()
    
    # Apply filters
    if status_filter:
        articles = articles.filter(status=status_filter)
    if journalist_filter:
        articles = articles.filter(journalist_id=journalist_filter)
    if publisher_filter:
        articles = articles.filter(publisher_id=publisher_filter)
    
    # Order by priority: submitted first, then by creation date
    articles = articles.order_by(
        '-status',  # submitted articles first
        '-created_at'
    )
    
    # Calculate statistics
    today = timezone.now().date()
    pending_articles_count = Article.objects.filter(status='submitted').count()
    approved_today_count = Article.objects.filter(
        status='approved',
        approved_at__date=today
    ).count()
    rejected_today_count = Article.objects.filter(
        status='rejected',
        updated_at__date=today
    ).count()
    total_articles_count = Article.objects.count()
    
    # Get dropdown options
    journalists = CustomUser.objects.filter(role='journalist').order_by('username')
    publishers = Publisher.objects.all().order_by('name')
    
    context = {
        'articles': articles,
        'pending_articles_count': pending_articles_count,
        'approved_today_count': approved_today_count,
        'rejected_today_count': rejected_today_count,
        'total_articles_count': total_articles_count,
        'journalists': journalists,
        'publishers': publishers,
    }
    
    return render(request, 'news/editor_dashboard.html', context)


@user_passes_test(is_editor)
@require_http_methods(["POST"])
def approve_article_view(request, article_id):
    """
    API endpoint for editors to approve articles.
    Returns JSON response for AJAX calls.
    """
    try:
        article = get_object_or_404(Article, id=article_id)
        
        # Validate that article can be approved
        if not article.can_be_approved():
            return JsonResponse({
                'success': False,
                'error': 'Article must be submitted for review before approval.'
            })
        
        # Approve the article
        article.approve(request.user)
        
        return JsonResponse({
            'success': True,
            'message': f'Article "{article.title}" has been approved successfully.'
        })
        
    except Article.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': ARTICLE_NOT_FOUND_ERROR
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })


@user_passes_test(is_editor)
@require_http_methods(["POST"])
def reject_article_view(request, article_id):
    """
    API endpoint for editors to reject articles.
    Expects JSON body with rejection reason.
    """
    try:
        article = get_object_or_404(Article, id=article_id)
        
        # Parse JSON body for rejection reason
        try:
            data = json.loads(request.body)
            reason = data.get('reason', '').strip()
        except json.JSONDecodeError:
            return JsonResponse({
                'success': False,
                'error': 'Invalid JSON data.'
            })
        
        if not reason:
            return JsonResponse({
                'success': False,
                'error': 'Rejection reason is required.'
            })
        
        # Reject the article
        article.reject(request.user, reason)
        
        return JsonResponse({
            'success': True,
            'message': f'Article "{article.title}" has been rejected.'
        })
        
    except Article.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': ARTICLE_NOT_FOUND_ERROR
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })


@user_passes_test(is_editor)
@require_http_methods(["POST"])
def publish_article_view(request, article_id):
    """
    API endpoint for editors to publish approved articles.
    Returns JSON response for AJAX calls.
    """
    try:
        article = get_object_or_404(Article, id=article_id)
        
        # Validate that article can be published
        if not article.can_be_published():
            return JsonResponse({
                'success': False,
                'error': 'Article must be approved before publishing.'
            })
        
        # Publish the article
        article.publish()
        
        return JsonResponse({
            'success': True,
            'message': f'Article "{article.title}" has been published successfully.'
        })
        
    except Article.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': ARTICLE_NOT_FOUND_ERROR
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })


# ====== PUBLISHER MANAGEMENT VIEWS ======

@method_decorator(user_passes_test(is_editor_or_admin), name='dispatch')
class PublisherListView(ListView):
    model = Publisher
    template_name = 'news/publisher_list.html'
    context_object_name = 'publishers'
    paginate_by = 12

@method_decorator(user_passes_test(is_editor_or_admin), name='dispatch')
class PublisherCreateView(CreateView):
    model = Publisher
    template_name = 'news/publisher_form.html'
    fields = ['name', 'description', 'website', 'email', 'established_date', 'editors', 'journalists']
    success_url = reverse_lazy('publisher-list')
    
    def form_valid(self, form):
        messages.success(self.request, 'Publisher created successfully!')
        return super().form_valid(form)

@method_decorator(user_passes_test(is_editor_or_admin), name='dispatch')
class PublisherUpdateView(UpdateView):
    model = Publisher
    template_name = 'news/publisher_form.html'
    fields = ['name', 'description', 'website', 'email', 'established_date', 'editors', 'journalists']
    success_url = reverse_lazy('publisher-list')
    
    def form_valid(self, form):
        messages.success(self.request, 'Publisher updated successfully!')
        return super().form_valid(form)

@method_decorator(user_passes_test(is_editor_or_admin), name='dispatch')
class PublisherDeleteView(DeleteView):
    model = Publisher
    template_name = 'news/publisher_confirm_delete.html'
    success_url = reverse_lazy('publisher-list')
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Publisher deleted successfully!')
        return super().delete(request, *args, **kwargs)


# ====== SOCIAL MEDIA DASHBOARD VIEW ======

@user_passes_test(is_editor_or_admin)
def social_media_dashboard_view(request):
    """Social media management dashboard for editors and administrators."""
    from .social_media import SocialMediaManager
    
    context = {
        'twitter_configured': bool(
            hasattr(settings, 'TWITTER_CONSUMER_KEY') and 
            getattr(settings, 'TWITTER_CONSUMER_KEY', '')
        ),
        'auto_post_enabled': getattr(settings, 'SOCIAL_MEDIA_AUTO_POST', False),
        'test_mode': getattr(settings, 'SOCIAL_MEDIA_TEST_MODE', True),
        'recent_posts': [],  # Could be expanded to show recent social media posts
    }
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'test_connection':
            try:
                social_manager = SocialMediaManager()
                success = social_manager.test_twitter_connection()
                if success:
                    messages.success(request, 'Twitter connection successful!')
                else:
                    messages.error(request, 'Twitter connection failed. Please check your API credentials.')
            except Exception as e:
                messages.error(request, f'Twitter connection error: {str(e)}')
        
        elif action == 'toggle_auto_post':
            # This would require updating the settings dynamically
            messages.info(request, 'Auto-post setting can be changed in settings.py')
            
        return redirect('social-media-dashboard')
    
    return render(request, 'news/social_media_dashboard.html', context)


@user_passes_test(is_editor_or_admin)
def social_media_post_article_view(request, article_id):
    """Manually post an article to social media."""
    article = get_object_or_404(Article, id=article_id)
    
    if request.method == 'POST':
        try:
            from .social_media import SocialMediaManager
            social_manager = SocialMediaManager()
            
            # Post to Twitter
            success = social_manager.post_article_to_twitter(article)
            
            if success:
                messages.success(request, f'Article "{article.title}" posted to Twitter successfully!')
            else:
                messages.error(request, 'Failed to post article to Twitter. Please check your API configuration.')
                
        except Exception as e:
            messages.error(request, f'Error posting to social media: {str(e)}')
    
    return redirect('article-detail', pk=article_id)
