# news/models.py
from django.db import models
from ckeditor.fields import RichTextField
from django.conf import settings
from django.urls import reverse
from django.core.exceptions import ValidationError


class Publisher(models.Model):
    """
    Publisher model representing media organizations.
    Can have multiple editors and journalists associated with it.
    """
    name = models.CharField(
        max_length=200,
        unique=True,
        help_text="Name of the publishing organization"
    )
    description = models.TextField(
        blank=True,
        help_text="Description of the publisher"
    )
    website = models.URLField(
        blank=True,
        help_text="Publisher's website URL"
    )
    email = models.EmailField(
        blank=True,
        help_text="Contact email for the publisher"
    )
    established_date = models.DateField(
        null=True,
        blank=True,
        help_text="Date when publisher was established"
    )
    
    # Multiple editors can manage a publisher
    editors = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='managed_publishers',
        limit_choices_to={'role': 'editor'},
        blank=True,
        help_text="Editors who manage this publisher"
    )
    
    # Multiple journalists can be associated with a publisher
    journalists = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='associated_publishers',
        limit_choices_to={'role': 'journalist'},
        blank=True,
        help_text="Journalists associated with this publisher"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
        verbose_name = "Publisher"
        verbose_name_plural = "Publishers"
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('publisher-detail', kwargs={'pk': self.pk})
    
    def get_published_articles_count(self):
        """Return count of published articles for this publisher."""
        return self.articles.filter(status='published').count()
    
    def get_total_subscribers_count(self):
        """Return total number of subscribers to this publisher."""
        return self.subscribers.count()
    
    def clean(self):
        """Validate publisher data."""
        super().clean()
        if self.name and len(self.name.strip()) < 2:
            raise ValidationError({'name': 'Publisher name must be at least 2 characters long.'})

class Newsletter(models.Model):
    title = models.CharField(max_length=200)
    content = RichTextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    journalist = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='authored_newsletters',
        limit_choices_to={'role': 'journalist'}
    )
    publisher = models.ForeignKey(
        'Publisher',
        on_delete=models.CASCADE,
        related_name='newsletters',
        null=True,
        blank=True
    )
    subscribers = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='subscribed_newsletters',
        blank=True,
        limit_choices_to={'role': 'reader'}
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('newsletter-detail', kwargs={'pk': self.pk})

class Article(models.Model):
    """
    Article model with approval workflow and editor tracking.
    Supports the complete editorial process from draft to publication.
    """
    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('submitted', 'Submitted for Review'),
        ('approved', 'Approved for Publication'),
        ('published', 'Published'),
        ('rejected', 'Rejected'),
    )

    title = models.CharField(
        max_length=200,
        help_text="Article title"
    )
    content = RichTextField(
        help_text="Main article content"
    )
    summary = models.TextField(
        max_length=500,
        blank=True,
        help_text="Brief summary of the article (optional)"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft',
        help_text="Current status of the article"
    )
    
    # Approval tracking fields
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_articles',
        limit_choices_to={'role': 'editor'},
        help_text="Editor who approved this article"
    )
    approved_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Timestamp when article was approved"
    )
    rejection_reason = models.TextField(
        blank=True,
        help_text="Reason for rejection (if applicable)"
    )
    
    # Timestamps
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When the article was created"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="When the article was last updated"
    )
    published_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When the article was published"
    )
    
    # Relationships
    journalist = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='authored_articles',
        limit_choices_to={'role': 'journalist'},
        help_text="Journalist who wrote this article"
    )
    
    publisher = models.ForeignKey(
        'Publisher',
        on_delete=models.CASCADE,
        related_name='articles',
        null=True,
        blank=True,
        help_text="Publisher associated with this article"
    )
    
    # SEO and metadata
    tags = models.CharField(
        max_length=200,
        blank=True,
        help_text="Comma-separated tags for categorization"
    )
    featured = models.BooleanField(
        default=False,
        help_text="Whether this article should be featured"
    )
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Article"
        verbose_name_plural = "Articles"
        indexes = [
            models.Index(fields=['status', '-created_at']),
            models.Index(fields=['journalist', '-created_at']),
            models.Index(fields=['publisher', '-created_at']),
        ]
    
    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"
    
    def get_absolute_url(self):
        return reverse('article-detail', kwargs={'pk': self.pk})
    
    def is_approved(self):
        """Check if article has been approved by an editor."""
        return self.status == 'approved'
    
    def is_published(self):
        """Check if article is published."""
        return self.status == 'published'
    
    def can_be_approved(self):
        """Check if article can be approved (must be submitted)."""
        return self.status == 'submitted'
    
    def can_be_published(self):
        """Check if article can be published (must be approved)."""
        return self.status == 'approved'
    
    def approve(self, editor_user):
        """
        Approve the article for publication.
        
        Args:
            editor_user: The editor approving the article
        """
        if editor_user.role != 'editor':
            raise ValidationError("Only editors can approve articles.")
        
        if not self.can_be_approved():
            raise ValidationError("Article must be submitted for review before approval.")
        
        from django.utils import timezone
        self.status = 'approved'
        self.approved_by = editor_user
        self.approved_at = timezone.now()
        self.rejection_reason = ''  # Clear any previous rejection reason
        self.save(update_fields=['status', 'approved_by', 'approved_at', 'rejection_reason'])
    
    def reject(self, editor_user, reason=''):
        """
        Reject the article.
        
        Args:
            editor_user: The editor rejecting the article
            reason: Reason for rejection
        """
        if editor_user.role != 'editor':
            raise ValidationError("Only editors can reject articles.")
        
        self.status = 'rejected'
        self.rejection_reason = reason
        self.approved_by = None
        self.approved_at = None
        self.save(update_fields=['status', 'rejection_reason', 'approved_by', 'approved_at'])
    
    def publish(self):
        """Publish the article (must be approved first)."""
        if not self.can_be_published():
            raise ValidationError("Article must be approved before publishing.")
        
        from django.utils import timezone
        from django.conf import settings
        self.status = 'published'
        self.published_at = timezone.now()
        self.save(update_fields=['status', 'published_at'])
        
        # Auto-post to social media if enabled
        if getattr(settings, 'SOCIAL_MEDIA_AUTO_POST', False):
            try:
                from .social_media import post_article_to_social_media
                social_result = post_article_to_social_media(self)
                # Log the result but don't fail the publish operation
                import logging
                logger = logging.getLogger(__name__)
                if social_result.get('overall_success'):
                    logger.info(f"Article {self.id} successfully posted to social media")
                else:
                    logger.warning(f"Article {self.id} published but social media posting failed")
            except Exception as e:
                # Don't fail the publish operation if social media posting fails
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Social media posting failed for article {self.id}: {str(e)}")
    
    def get_tag_list(self):
        """Return tags as a list."""
        if self.tags:
            return [tag.strip() for tag in self.tags.split(',') if tag.strip()]
        return []
    
    def clean(self):
        """Validate article data."""
        super().clean()
        
        if self.title and len(self.title.strip()) < 5:
            raise ValidationError({'title': 'Article title must be at least 5 characters long.'})
        
        if self.content and len(self.content.strip()) < 50:
            raise ValidationError({'content': 'Article content must be at least 50 characters long.'})
        
        # Validate status transitions
        if self.pk:  # Only validate for existing articles
            old_instance = Article.objects.get(pk=self.pk)
            if old_instance.status == 'published' and self.status != 'published':
                raise ValidationError({'status': 'Published articles cannot be reverted to other statuses.'})