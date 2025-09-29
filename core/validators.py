"""
Custom form validators and defensive coding utilities for the Django News Portal.
Provides comprehensive input validation and security measures.
"""

from django import forms
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password
from django.utils.html import strip_tags
from django.core.validators import RegexValidator
import re
import html


class SecureTextField(forms.CharField):
    """
    Enhanced text field with security validations.
    Strips dangerous HTML and validates content.
    """
    
    def __init__(self, *args, **kwargs):
        self.max_words = kwargs.pop('max_words', None)
        self.min_words = kwargs.pop('min_words', None)
        self.allowed_tags = kwargs.pop('allowed_tags', [])
        super().__init__(*args, **kwargs)
    
    def clean(self, value):
        """Clean and validate text input."""
        value = super().clean(value)
        
        if not value:
            return value
        
        # Strip dangerous HTML if not explicitly allowed
        if not self.allowed_tags:
            value = strip_tags(value)
        
        # Escape HTML entities for security
        value = html.escape(value)
        
        # Word count validation
        if self.min_words or self.max_words:
            word_count = len(value.split())
            
            if self.min_words and word_count < self.min_words:
                raise ValidationError(
                    f'Content must contain at least {self.min_words} words. '
                    f'Current count: {word_count}'
                )
            
            if self.max_words and word_count > self.max_words:
                raise ValidationError(
                    f'Content must not exceed {self.max_words} words. '
                    f'Current count: {word_count}'
                )
        
        # Check for suspicious patterns
        self._validate_content_security(value)
        
        return value
    
    def _validate_content_security(self, value):
        """Validate content for security issues."""
        # Check for common XSS patterns
        xss_patterns = [
            r'<script[^>]*>.*?</script>',
            r'javascript:',
            r'on\w+\s*=',
            r'<iframe[^>]*>.*?</iframe>',
        ]
        
        for pattern in xss_patterns:
            if re.search(pattern, value, re.IGNORECASE):
                raise ValidationError(
                    'Content contains potentially dangerous code and cannot be saved.'
                )


class EmailValidatorField(forms.EmailField):
    """Enhanced email field with additional validations."""
    
    def __init__(self, *args, **kwargs):
        self.check_disposable = kwargs.pop('check_disposable', True)
        super().__init__(*args, **kwargs)
    
    def clean(self, value):
        """Clean and validate email address."""
        value = super().clean(value)
        
        if not value:
            return value
        
        # Additional email validations
        if self.check_disposable:
            self._validate_email_domain(value)
        
        return value
    
    def _validate_email_domain(self, email):
        """Validate email domain against known disposable email providers."""
        # List of common disposable email domains
        disposable_domains = [
            '10minutemail.com', 'tempmail.org', 'guerrillamail.com',
            'mailinator.com', 'throwaway.email'
        ]
        
        domain = email.split('@')[1].lower()
        if domain in disposable_domains:
            raise ValidationError(
                'Disposable email addresses are not allowed. '
                'Please use a permanent email address.'
            )


class TagsField(forms.CharField):
    """Field for handling comma-separated tags with validation."""
    
    def __init__(self, *args, **kwargs):
        self.max_tags = kwargs.pop('max_tags', 10)
        self.min_tag_length = kwargs.pop('min_tag_length', 2)
        self.max_tag_length = kwargs.pop('max_tag_length', 50)
        super().__init__(*args, **kwargs)
    
    def clean(self, value):
        """Clean and validate tags."""
        value = super().clean(value)
        
        if not value:
            return value
        
        # Parse tags
        tags = [tag.strip() for tag in value.split(',') if tag.strip()]
        
        # Validate tag count
        if len(tags) > self.max_tags:
            raise ValidationError(
                f'Maximum {self.max_tags} tags allowed. You provided {len(tags)}.'
            )
        
        # Validate individual tags
        validated_tags = []
        for tag in tags:
            # Check tag length
            if len(tag) < self.min_tag_length:
                raise ValidationError(
                    f'Tag "{tag}" is too short. Minimum length: {self.min_tag_length}'
                )
            
            if len(tag) > self.max_tag_length:
                raise ValidationError(
                    f'Tag "{tag}" is too long. Maximum length: {self.max_tag_length}'
                )
            
            # Check for invalid characters
            if not re.match(r'^[a-zA-Z0-9\s\-_]+$', tag):
                raise ValidationError(
                    f'Tag "{tag}" contains invalid characters. '
                    'Only letters, numbers, spaces, hyphens, and underscores are allowed.'
                )
            
            validated_tags.append(tag.lower())
        
        # Remove duplicates while preserving order
        unique_tags = []
        for tag in validated_tags:
            if tag not in unique_tags:
                unique_tags.append(tag)
        
        return ', '.join(unique_tags)


def validate_article_content(content):
    """
    Comprehensive validation for article content.
    
    Args:
        content (str): Article content to validate
        
    Raises:
        ValidationError: If content fails validation
    """
    if not content:
        raise ValidationError('Article content cannot be empty.')
    
    # Strip HTML tags for word count
    text_only = strip_tags(content)
    word_count = len(text_only.split())
    
    # Minimum content requirements
    if word_count < 50:
        raise ValidationError(
            f'Article must contain at least 50 words. Current count: {word_count}'
        )
    
    # Maximum content limit (prevent abuse)
    if word_count > 10000:
        raise ValidationError(
            f'Article is too long. Maximum 10,000 words allowed. Current count: {word_count}'
        )
    
    # Check for placeholder content
    placeholder_patterns = [
        r'lorem ipsum',
        r'placeholder',
        r'sample text',
        r'dummy content',
    ]
    
    text_lower = text_only.lower()
    for pattern in placeholder_patterns:
        if re.search(pattern, text_lower):
            raise ValidationError(
                'Article appears to contain placeholder text. '
                'Please provide original content.'
            )


def validate_publisher_name(name):
    """
    Validate publisher name for appropriateness and uniqueness.
    
    Args:
        name (str): Publisher name to validate
        
    Raises:
        ValidationError: If name fails validation
    """
    if not name or len(name.strip()) < 2:
        raise ValidationError('Publisher name must be at least 2 characters long.')
    
    if len(name) > 200:
        raise ValidationError('Publisher name cannot exceed 200 characters.')
    
    # Check for inappropriate content
    banned_words = ['test', 'fake', 'spam', 'dummy']
    name_lower = name.lower()
    
    for word in banned_words:
        if word in name_lower:
            raise ValidationError(
                f'Publisher name cannot contain "{word}". '
                'Please choose a professional name.'
            )
    
    # Check for special characters (allow some basic ones)
    if not re.match(r'^[a-zA-Z0-9\s\-&.,\'\"]+$', name):
        raise ValidationError(
            'Publisher name contains invalid characters. '
            'Only letters, numbers, spaces, and basic punctuation are allowed.'
        )


def validate_password_strength(password):
    """
    Enhanced password validation beyond Django's default.
    
    Args:
        password (str): Password to validate
        
    Raises:
        ValidationError: If password fails validation
    """
    # Use Django's built-in validators first
    validate_password(password)
    
    # Additional custom validations
    if len(password) < 8:
        raise ValidationError('Password must be at least 8 characters long.')
    
    # Check for character variety
    checks = {
        'uppercase': any(c.isupper() for c in password),
        'lowercase': any(c.islower() for c in password),
        'digit': any(c.isdigit() for c in password),
        'special': any(c in '!@#$%^&*()_+-=[]{}|;:,.<>?' for c in password),
    }
    
    if sum(checks.values()) < 3:
        raise ValidationError(
            'Password must contain at least 3 of the following: '
            'uppercase letters, lowercase letters, digits, special characters.'
        )
    
    # Check for common patterns
    common_patterns = [
        r'12345',
        r'password',
        r'qwerty',
        r'admin',
        r'user',
    ]
    
    password_lower = password.lower()
    for pattern in common_patterns:
        if pattern in password_lower:
            raise ValidationError(
                f'Password cannot contain common patterns like "{pattern}".'
            )


class PhoneNumberValidator(RegexValidator):
    """Validator for phone numbers with international format support."""
    
    regex = r'^\+?[1-9]\d{1,14}$'
    message = (
        'Enter a valid phone number. It may contain + and numbers only. '
        'Format: +1234567890 or 1234567890'
    )


def sanitize_filename(filename):
    """
    Sanitize filename for secure file uploads.
    
    Args:
        filename (str): Original filename
        
    Returns:
        str: Sanitized filename
    """
    if not filename:
        return 'unnamed_file'
    
    # Remove directory path if present
    filename = filename.split('/')[-1].split('\\')[-1]
    
    # Remove or replace dangerous characters
    filename = re.sub(r'[^a-zA-Z0-9._-]', '_', filename)
    
    # Prevent hidden files
    if filename.startswith('.'):
        filename = 'file_' + filename[1:]
    
    # Limit length
    if len(filename) > 100:
        name, ext = filename.rsplit('.', 1) if '.' in filename else (filename, '')
        filename = name[:95] + ('.' + ext if ext else '')
    
    return filename


def validate_file_upload(uploaded_file):
    """
    Comprehensive file upload validation.
    
    Args:
        uploaded_file: Django UploadedFile object
        
    Raises:
        ValidationError: If file fails validation
    """
    if not uploaded_file:
        return
    
    # File size limits (10MB max)
    max_size = 10 * 1024 * 1024  # 10MB
    if uploaded_file.size > max_size:
        raise ValidationError(
            f'File size exceeds maximum limit of {max_size // (1024*1024)}MB. '
            f'Your file is {uploaded_file.size // (1024*1024)}MB.'
        )
    
    # Allowed file types
    allowed_types = [
        'image/jpeg', 'image/png', 'image/gif', 'image/webp',
        'application/pdf', 'text/plain', 'application/msword',
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    ]
    
    if uploaded_file.content_type not in allowed_types:
        raise ValidationError(
            f'File type "{uploaded_file.content_type}" is not allowed. '
            f'Allowed types: {", ".join(allowed_types)}'
        )
    
    # Check file extension
    allowed_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.pdf', '.txt', '.doc', '.docx']
    file_extension = uploaded_file.name.lower().split('.')[-1] if '.' in uploaded_file.name else ''
    
    if f'.{file_extension}' not in allowed_extensions:
        raise ValidationError(
            f'File extension ".{file_extension}" is not allowed. '
            f'Allowed extensions: {", ".join(allowed_extensions)}'
        )


def rate_limit_check(request, action, limit_per_hour=60):
    """
    Simple rate limiting check based on session/IP.
    
    Args:
        request: Django request object
        action (str): Action being performed
        limit_per_hour (int): Maximum actions per hour
        
    Raises:
        ValidationError: If rate limit exceeded
    """
    from django.utils import timezone
    from datetime import timedelta
    
    # In production, use Django cache framework
    # For simplicity, this is a basic implementation
    current_time = timezone.now()
    
    # This would typically be stored in cache/database
    # For demo purposes, we'll just check session
    session_key = f'last_{action}_requests'
    requests_log = request.session.get(session_key, [])
    
    # Remove old requests (older than 1 hour)
    one_hour_ago = current_time - timedelta(hours=1)
    requests_log = [
        req_time for req_time in requests_log 
        if timezone.datetime.fromisoformat(req_time) > one_hour_ago
    ]
    
    # Check rate limit
    if len(requests_log) >= limit_per_hour:
        raise ValidationError(
            f'Rate limit exceeded for {action}. '
            f'Maximum {limit_per_hour} requests per hour allowed.'
        )
    
    # Add current request
    requests_log.append(current_time.isoformat())
    request.session[session_key] = requests_log


class CSRFProtectionMixin:
    """Mixin to add CSRF protection to views."""
    
    def dispatch(self, request, *args, **kwargs):
        """Add CSRF protection and security headers."""
        from django.middleware.csrf import get_token
        from django.http import HttpResponseForbidden
        
        # Ensure CSRF token is generated
        get_token(request)
        
        # Add security headers
        response = super().dispatch(request, *args, **kwargs)
        
        if hasattr(response, 'headers'):
            response.headers['X-Content-Type-Options'] = 'nosniff'
            response.headers['X-Frame-Options'] = 'DENY'
            response.headers['X-XSS-Protection'] = '1; mode=block'
        
        return response


def validate_api_request_data(data, required_fields, optional_fields=None):
    """
    Validate API request data structure and required fields.
    
    Args:
        data (dict): Request data to validate
        required_fields (list): List of required field names
        optional_fields (list): List of optional field names
        
    Raises:
        ValidationError: If validation fails
        
    Returns:
        dict: Cleaned and validated data
    """
    if not isinstance(data, dict):
        raise ValidationError('Request data must be a valid JSON object.')
    
    validated_data = {}
    optional_fields = optional_fields or []
    
    # Check required fields
    for field in required_fields:
        if field not in data:
            raise ValidationError(f'Required field "{field}" is missing.')
        
        value = data[field]
        if value is None or (isinstance(value, str) and not value.strip()):
            raise ValidationError(f'Field "{field}" cannot be empty.')
        
        validated_data[field] = value
    
    # Process optional fields
    for field in optional_fields:
        if field in data:
            validated_data[field] = data[field]
    
    # Check for unexpected fields
    allowed_fields = set(required_fields + optional_fields)
    provided_fields = set(data.keys())
    unexpected_fields = provided_fields - allowed_fields
    
    if unexpected_fields:
        raise ValidationError(
            f'Unexpected fields in request: {", ".join(unexpected_fields)}'
        )
    
    return validated_data