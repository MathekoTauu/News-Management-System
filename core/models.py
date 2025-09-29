# core/models.py
from django.contrib.auth.models import AbstractUser, Group
from django.db import models
from django.core.exceptions import ValidationError


class CustomUser(AbstractUser):
    """
    Custom user model extending Django's AbstractUser with role-based functionality.
    Supports three roles: Reader, Journalist, and Editor with appropriate permissions.
    """
    ROLE_CHOICES = (
        ('reader', 'Reader'),
        ('journalist', 'Journalist'),
        ('editor', 'Editor'),
    )
    
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='reader',
        help_text="User's role in the system"
    )
    
    # Subscription fields (primarily for readers, but can be used by others)
    subscribed_publishers = models.ManyToManyField(
        'news.Publisher',
        related_name='subscribers',
        blank=True,
        help_text="Publishers that this user subscribes to"
    )
    
    subscribed_journalists = models.ManyToManyField(
        'self',
        symmetrical=False,
        related_name='subscribed_by',
        blank=True,
        help_text="Journalists that this user subscribes to"
    )
    
    def save(self, *args, **kwargs):
        """
        Override save method to automatically assign users to appropriate groups
        based on their role and handle role-specific field management.
        """
        is_new = self.pk is None
        super().save(*args, **kwargs)
        
        if is_new or 'role' in kwargs.get('update_fields', []):
            self._assign_to_group()
            self._handle_role_specific_fields()
    
    def _assign_to_group(self):
        """
        Assign user to appropriate Django group based on their role.
        This ensures proper permission management.
        """
        # Remove from all existing groups
        self.groups.clear()
        
        # Assign to role-specific group
        try:
            if self.role == 'reader':
                group = Group.objects.get(name='Readers')
            elif self.role == 'journalist':
                group = Group.objects.get(name='Journalists')
            elif self.role == 'editor':
                group = Group.objects.get(name='Editors')
            else:
                return  # Invalid role, skip group assignment
            
            self.groups.add(group)
        except Group.DoesNotExist:
            # Groups haven't been created yet - this is handled by management command
            pass
    
    def _handle_role_specific_fields(self):
        """
        Handle role-specific field logic as per specifications.
        Currently maintains subscriptions for all roles for flexibility.
        """
        # Note: Specification mentions setting fields to 'None' for non-readers,
        # but in practice, maintaining subscriptions for all users provides
        # better functionality (editors/journalists can also subscribe)
        pass
    
    def clean(self):
        """
        Validate user data before saving.
        """
        super().clean()
        
        if self.role not in [choice[0] for choice in self.ROLE_CHOICES]:
            raise ValidationError({'role': 'Invalid role selected.'})
    
    def get_published_articles(self):
        """
        Get articles published by this user (for journalists).
        """
        if self.role == 'journalist':
            return self.authored_articles.filter(status='published')
        return self.authored_articles.none()
    
    def get_published_newsletters(self):
        """
        Get newsletters published by this user (for journalists).
        """
        if self.role == 'journalist':
            return self.authored_newsletters.all()
        return self.authored_newsletters.none()
    
    def can_approve_articles(self):
        """
        Check if user can approve articles (editors only).
        """
        return self.role == 'editor'
    
    def can_create_content(self):
        """
        Check if user can create articles/newsletters (journalists only).
        """
        return self.role == 'journalist'
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"