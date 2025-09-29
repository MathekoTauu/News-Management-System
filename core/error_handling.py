"""
Enhanced error handling and logging utilities for the Django News Portal.
Provides comprehensive error management, logging, and debugging capabilities.
"""

import logging
import traceback
import sys
from datetime import datetime
from functools import wraps
from typing import Any, Callable, Dict, Optional, Tuple

from django.conf import settings
from django.core.mail import mail_admins
from django.http import JsonResponse, HttpResponse
from django.shortcuts import render
from django.utils import timezone
from django.core.exceptions import ValidationError, PermissionDenied
from django.db import transaction, IntegrityError
from django.contrib import messages
from django.urls import reverse


# Configure logging
logger = logging.getLogger(__name__)


class ErrorHandler:
    """Centralized error handling and logging."""
    
    @staticmethod
    def log_error(error: Exception, context: Dict[str, Any] = None, user=None) -> str:
        """
        Log error with context information.
        
        Args:
            error: Exception that occurred
            context: Additional context information
            user: User who encountered the error
            
        Returns:
            str: Error ID for tracking
        """
        error_id = f"ERR_{timezone.now().strftime('%Y%m%d_%H%M%S')}_{id(error)}"
        
        error_info = {
            'error_id': error_id,
            'error_type': type(error).__name__,
            'error_message': str(error),
            'traceback': traceback.format_exc(),
            'timestamp': timezone.now().isoformat(),
            'user': str(user) if user else 'Anonymous',
            'context': context or {}
        }
        
        # Log the error
        logger.error(
            f"Error {error_id}: {error_info['error_type']} - {error_info['error_message']}",
            extra={'error_info': error_info}
        )
        
        # Send email to admins for critical errors
        if isinstance(error, (IntegrityError, PermissionDenied)) and settings.DEBUG is False:
            try:
                mail_admins(
                    subject=f"Critical Error: {error_id}",
                    message=f"Error ID: {error_id}\n"
                           f"Type: {error_info['error_type']}\n"
                           f"Message: {error_info['error_message']}\n"
                           f"User: {error_info['user']}\n"
                           f"Time: {error_info['timestamp']}\n\n"
                           f"Traceback:\n{error_info['traceback']}",
                    fail_silently=True
                )
            except Exception:
                pass  # Don't let email failures break error handling
        
        return error_id
    
    @staticmethod
    def handle_view_error(request, error: Exception, template_name: str = None) -> HttpResponse:
        """
        Handle errors in views with appropriate response.
        
        Args:
            request: Django request object
            error: Exception that occurred
            template_name: Optional template for error page
            
        Returns:
            HttpResponse: Appropriate error response
        """
        error_id = ErrorHandler.log_error(error, context={
            'path': request.path,
            'method': request.method,
            'user_agent': request.META.get('HTTP_USER_AGENT', 'Unknown')
        }, user=getattr(request, 'user', None))
        
        # Add user-friendly message
        if hasattr(request, 'user') and request.user.is_authenticated:
            messages.error(
                request,
                f"An error occurred while processing your request. "
                f"Error ID: {error_id}. Please try again or contact support if the problem persists."
            )
        
        # Return appropriate response based on request type
        if request.headers.get('Accept', '').startswith('application/json'):
            return JsonResponse({
                'error': True,
                'message': 'An error occurred while processing your request.',
                'error_id': error_id
            }, status=500)
        
        # Render error template
        template_name = template_name or 'errors/500.html'
        return render(request, template_name, {
            'error_id': error_id,
            'error_message': 'An unexpected error occurred.'
        }, status=500)


def safe_execute(operation_name: str = None, fallback_value: Any = None):
    """
    Decorator for safe execution of functions with error handling.
    
    Args:
        operation_name: Name of the operation for logging
        fallback_value: Value to return if operation fails
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                error_context = {
                    'function': func.__name__,
                    'operation': operation_name or func.__name__,
                    'args': str(args)[:200],  # Limit length
                    'kwargs': str(kwargs)[:200]
                }
                
                ErrorHandler.log_error(e, context=error_context)
                
                # Return fallback value or re-raise based on error type
                if isinstance(e, (ValidationError, PermissionDenied)):
                    raise  # Re-raise validation and permission errors
                
                return fallback_value
        
        return wrapper
    return decorator


def database_transaction_handler(func: Callable) -> Callable:
    """
    Decorator for handling database transactions with comprehensive error handling.
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            with transaction.atomic():
                return func(*args, **kwargs)
        except IntegrityError as e:
            error_context = {
                'function': func.__name__,
                'error_type': 'database_integrity',
                'operation': 'database_transaction'
            }
            
            ErrorHandler.log_error(e, context=error_context)
            
            # Convert to user-friendly validation error
            if 'UNIQUE constraint failed' in str(e):
                raise ValidationError(
                    'This record already exists. Please check your input and try again.'
                )
            elif 'NOT NULL constraint failed' in str(e):
                raise ValidationError(
                    'Required information is missing. Please fill in all required fields.'
                )
            else:
                raise ValidationError(
                    'A database error occurred. Please try again or contact support.'
                )
        
        except Exception as e:
            error_context = {
                'function': func.__name__,
                'error_type': 'unexpected_database_error',
                'operation': 'database_transaction'
            }
            
            ErrorHandler.log_error(e, context=error_context)
            raise
    
    return wrapper


class APIErrorHandler:
    """Specialized error handling for API endpoints."""
    
    @staticmethod
    def handle_api_error(error: Exception, request=None) -> JsonResponse:
        """
        Handle API errors and return appropriate JSON response.
        
        Args:
            error: Exception that occurred
            request: Django request object
            
        Returns:
            JsonResponse: Standardized error response
        """
        error_id = ErrorHandler.log_error(error, context={
            'api_endpoint': getattr(request, 'path', 'unknown'),
            'method': getattr(request, 'method', 'unknown')
        }, user=getattr(request, 'user', None))
        
        # Determine status code and message based on error type
        status_code = 500
        error_message = 'An internal server error occurred.'
        error_code = 'INTERNAL_ERROR'
        
        if isinstance(error, ValidationError):
            status_code = 400
            error_message = str(error) if str(error) else 'Invalid input data.'
            error_code = 'VALIDATION_ERROR'
        elif isinstance(error, PermissionDenied):
            status_code = 403
            error_message = 'You do not have permission to perform this action.'
            error_code = 'PERMISSION_DENIED'
        elif isinstance(error, ValueError):
            status_code = 400
            error_message = 'Invalid request data.'
            error_code = 'INVALID_DATA'
        
        response_data = {
            'error': True,
            'error_code': error_code,
            'message': error_message,
            'error_id': error_id,
            'timestamp': timezone.now().isoformat()
        }
        
        # Add debug information in development
        if settings.DEBUG:
            response_data['debug'] = {
                'error_type': type(error).__name__,
                'traceback': traceback.format_exc().split('\n')
            }
        
        return JsonResponse(response_data, status=status_code)


def api_error_handler(func: Callable) -> Callable:
    """Decorator for API view error handling."""
    @wraps(func)
    def wrapper(request, *args, **kwargs):
        try:
            return func(request, *args, **kwargs)
        except Exception as e:
            return APIErrorHandler.handle_api_error(e, request)
    
    return wrapper


class ValidationHelper:
    """Helper class for input validation and sanitization."""
    
    @staticmethod
    def validate_required_fields(data: Dict[str, Any], required_fields: list) -> Tuple[bool, str]:
        """
        Validate that required fields are present and not empty.
        
        Args:
            data: Dictionary of data to validate
            required_fields: List of required field names
            
        Returns:
            Tuple[bool, str]: (is_valid, error_message)
        """
        missing_fields = []
        
        for field in required_fields:
            if field not in data or not data[field]:
                missing_fields.append(field)
        
        if missing_fields:
            return False, f"Missing required fields: {', '.join(missing_fields)}"
        
        return True, ""
    
    @staticmethod
    def sanitize_input(value: Any, input_type: str = 'string') -> Any:
        """
        Sanitize input based on expected type.
        
        Args:
            value: Value to sanitize
            input_type: Expected type ('string', 'integer', 'email', etc.)
            
        Returns:
            Sanitized value
        """
        if value is None:
            return None
        
        try:
            if input_type == 'string':
                return str(value).strip()
            elif input_type == 'integer':
                return int(value)
            elif input_type == 'float':
                return float(value)
            elif input_type == 'email':
                return str(value).lower().strip()
            elif input_type == 'boolean':
                if isinstance(value, str):
                    return value.lower() in ('true', '1', 'yes', 'on')
                return bool(value)
            else:
                return value
        except (ValueError, TypeError):
            raise ValidationError(f"Invalid {input_type} value: {value}")


class PerformanceMonitor:
    """Monitor and log performance metrics."""
    
    def __init__(self, operation_name: str):
        self.operation_name = operation_name
        self.start_time = None
        self.end_time = None
    
    def __enter__(self):
        self.start_time = timezone.now()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.end_time = timezone.now()
        duration = (self.end_time - self.start_time).total_seconds()
        
        # Log performance metrics
        logger.info(
            f"Performance: {self.operation_name} completed in {duration:.3f}s",
            extra={
                'operation': self.operation_name,
                'duration': duration,
                'start_time': self.start_time.isoformat(),
                'end_time': self.end_time.isoformat()
            }
        )
        
        # Log warning for slow operations
        if duration > 5.0:  # 5 seconds threshold
            logger.warning(
                f"Slow operation detected: {self.operation_name} took {duration:.3f}s"
            )


def monitor_performance(operation_name: str):
    """Decorator for monitoring function performance."""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            with PerformanceMonitor(f"{operation_name or func.__name__}"):
                return func(*args, **kwargs)
        return wrapper
    return decorator


class SecurityValidator:
    """Security validation utilities."""
    
    @staticmethod
    def validate_user_permissions(user, required_permissions: list) -> bool:
        """
        Validate user has required permissions.
        
        Args:
            user: Django user object
            required_permissions: List of required permission strings
            
        Returns:
            bool: True if user has all required permissions
        """
        if not user or not user.is_authenticated:
            return False
        
        for permission in required_permissions:
            if not user.has_perm(permission):
                return False
        
        return True
    
    @staticmethod
    def validate_object_access(user, obj, action: str = 'view') -> bool:
        """
        Validate user can access specific object.
        
        Args:
            user: Django user object
            obj: Object to check access for
            action: Type of access ('view', 'edit', 'delete')
            
        Returns:
            bool: True if user can access object
        """
        if not user or not user.is_authenticated:
            return False
        
        # Check if user is the owner
        if hasattr(obj, 'author') and obj.author == user:
            return True
        
        # Check if user is an editor (for articles)
        if hasattr(user, 'role') and user.role == 'editor':
            return True
        
        # Check specific model permissions
        model_name = obj._meta.model_name
        app_label = obj._meta.app_label
        
        permission_map = {
            'view': f'{app_label}.view_{model_name}',
            'edit': f'{app_label}.change_{model_name}',
            'delete': f'{app_label}.delete_{model_name}'
        }
        
        required_permission = permission_map.get(action)
        if required_permission:
            return user.has_perm(required_permission)
        
        return False


def require_permissions(permissions: list):
    """Decorator to require specific permissions for view access."""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(request, *args, **kwargs):
            if not SecurityValidator.validate_user_permissions(request.user, permissions):
                raise PermissionDenied(
                    "You do not have the required permissions to access this resource."
                )
            return func(request, *args, **kwargs)
        return wrapper
    return decorator


class ResponseBuilder:
    """Helper for building consistent API responses."""
    
    @staticmethod
    def success(data: Any = None, message: str = "Operation successful") -> JsonResponse:
        """Build successful response."""
        response_data = {
            'success': True,
            'message': message,
            'timestamp': timezone.now().isoformat()
        }
        
        if data is not None:
            response_data['data'] = data
        
        return JsonResponse(response_data)
    
    @staticmethod
    def error(message: str, error_code: str = None, status: int = 400) -> JsonResponse:
        """Build error response."""
        response_data = {
            'success': False,
            'error': True,
            'message': message,
            'timestamp': timezone.now().isoformat()
        }
        
        if error_code:
            response_data['error_code'] = error_code
        
        return JsonResponse(response_data, status=status)
    
    @staticmethod
    def paginated(data: list, page_info: Dict[str, Any], message: str = "Data retrieved successfully") -> JsonResponse:
        """Build paginated response."""
        return JsonResponse({
            'success': True,
            'message': message,
            'data': data,
            'pagination': page_info,
            'timestamp': timezone.now().isoformat()
        })


# Global exception handler for unhandled exceptions
def global_exception_handler(exc_type, exc_value, exc_traceback):
    """Global exception handler for logging unhandled exceptions."""
    if issubclass(exc_type, KeyboardInterrupt):
        # Don't log keyboard interrupts
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return
    
    ErrorHandler.log_error(exc_value, context={
        'global_handler': True,
        'exception_type': exc_type.__name__
    })
    
    # Call the default exception handler
    sys.__excepthook__(exc_type, exc_value, exc_traceback)


# Install global exception handler
sys.excepthook = global_exception_handler