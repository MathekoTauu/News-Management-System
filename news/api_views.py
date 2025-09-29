from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, filters
from rest_framework.permissions import IsAuthenticated
from rest_framework.generics import ListAPIView
from rest_framework.pagination import PageNumberPagination
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from django.utils import timezone
from datetime import timedelta
from .models import Article, Newsletter, Publisher
from .serializers import ArticleSerializer, NewsletterSerializer, PublisherSerializer
from core.models import CustomUser


class StandardResultsSetPagination(PageNumberPagination):
    """
    Custom pagination class for API responses.
    """
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class SubscriptionBasedArticleListAPIView(ListAPIView):
    """
    Enhanced API view for retrieving articles based on user subscriptions.
    Supports filtering, pagination, and advanced subscription logic.
    """
    serializer_class = ArticleSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'publisher', 'journalist']
    search_fields = ['title', 'content', 'tags']
    ordering_fields = ['created_at', 'updated_at', 'published_at']
    ordering = ['-published_at', '-created_at']
    
    def get_queryset(self):
        """
        Return articles based on user's subscriptions with advanced filtering.
        """
        user = self.request.user
        
        # Get query parameters
        subscription_type = self.request.query_params.get('subscription_type', 'all')
        days_back = self.request.query_params.get('days_back', None)
        include_featured = self.request.query_params.get('featured', 'false').lower() == 'true'
        
        # Base queryset - only published articles
        base_queryset = Article.objects.filter(status='published').select_related(
            'journalist', 'publisher', 'approved_by'
        )
        
        # Filter by date range if specified
        if days_back:
            try:
                days_back = int(days_back)
                cutoff_date = timezone.now() - timedelta(days=days_back)
                base_queryset = base_queryset.filter(published_at__gte=cutoff_date)
            except ValueError:
                pass  # Invalid days_back parameter, ignore
        
        # Build subscription-based filters
        subscription_filters = Q()
        
        if subscription_type in ['all', 'journalists']:
            # Articles from subscribed journalists
            journalist_filter = Q(journalist__in=user.subscribed_journalists.all())
            subscription_filters |= journalist_filter
        
        if subscription_type in ['all', 'publishers']:
            # Articles from subscribed publishers
            publisher_filter = Q(publisher__in=user.subscribed_publishers.all())
            subscription_filters |= publisher_filter
        
        # Apply subscription filters
        if subscription_filters:
            queryset = base_queryset.filter(subscription_filters)
        else:
            # If no subscriptions, return empty queryset or featured articles
            if include_featured:
                queryset = base_queryset.filter(featured=True)
            else:
                queryset = Article.objects.none()
        
        # Include featured articles if requested
        if include_featured and subscription_filters:
            featured_articles = base_queryset.filter(featured=True)
            queryset = (queryset | featured_articles).distinct()
        
        return queryset.distinct()
    
    def list(self, request, *args, **kwargs):
        """
        Override list method to provide additional metadata.
        """
        response = super().list(request, *args, **kwargs)
        
        # Add metadata to response
        user = request.user
        metadata = {
            'user_subscriptions': {
                'journalists_count': user.subscribed_journalists.count(),
                'publishers_count': user.subscribed_publishers.count(),
                'total_subscriptions': (
                    user.subscribed_journalists.count() + 
                    user.subscribed_publishers.count()
                )
            },
            'filters_applied': {
                'subscription_type': request.query_params.get('subscription_type', 'all'),
                'days_back': request.query_params.get('days_back'),
                'featured_included': request.query_params.get('featured', 'false'),
                'search_query': request.query_params.get('search'),
            }
        }
        
        response.data['metadata'] = metadata
        return response


class NewsletterSubscriptionAPIView(ListAPIView):
    """
    API view for retrieving newsletters based on user subscriptions.
    """
    serializer_class = NewsletterSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'content']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """
        Return newsletters that the user is subscribed to.
        """
        user = self.request.user
        return Newsletter.objects.filter(subscribers=user).select_related(
            'journalist', 'publisher'
        )


class PublisherAPIView(ListAPIView):
    """
    API view for retrieving available publishers for subscription.
    """
    serializer_class = PublisherSerializer
    permission_classes = [IsAuthenticated]
    queryset = Publisher.objects.all().order_by('name')
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'description']


class JournalistAPIView(APIView):
    """
    API view for retrieving available journalists for subscription.
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """
        Return list of journalists available for subscription.
        """
        journalists = CustomUser.objects.filter(role='journalist').order_by('username')
        
        # Search functionality
        search_query = request.query_params.get('search', '')
        if search_query:
            journalists = journalists.filter(
                Q(username__icontains=search_query) |
                Q(first_name__icontains=search_query) |
                Q(last_name__icontains=search_query)
            )
        
        journalist_data = []
        for journalist in journalists:
            journalist_data.append({
                'id': journalist.id,
                'username': journalist.username,
                'full_name': journalist.get_full_name() or journalist.username,
                'email': journalist.email,
                'published_articles_count': journalist.authored_articles.filter(
                    status='published'
                ).count(),
                'is_subscribed': request.user.subscribed_journalists.filter(
                    id=journalist.id
                ).exists()
            })
        
        return Response({
            'journalists': journalist_data,
            'count': len(journalist_data)
        }, status=status.HTTP_200_OK)


class SubscriptionManagementAPIView(APIView):
    """
    API view for managing user subscriptions to publishers and journalists.
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """
        Subscribe to a publisher or journalist.
        Expected payload: {'type': 'publisher'|'journalist', 'id': int}
        """
        subscription_type = request.data.get('type')
        subscription_id = request.data.get('id')
        
        if not subscription_type or not subscription_id:
            return Response({
                'error': 'Both type and id are required.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            if subscription_type == 'publisher':
                publisher = Publisher.objects.get(id=subscription_id)
                request.user.subscribed_publishers.add(publisher)
                return Response({
                    'message': f'Successfully subscribed to {publisher.name}.'
                }, status=status.HTTP_200_OK)
            
            elif subscription_type == 'journalist':
                journalist = CustomUser.objects.get(id=subscription_id, role='journalist')
                request.user.subscribed_journalists.add(journalist)
                return Response({
                    'message': f'Successfully subscribed to {journalist.get_full_name() or journalist.username}.'
                }, status=status.HTTP_200_OK)
            
            else:
                return Response({
                    'error': 'Invalid subscription type. Use "publisher" or "journalist".'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        except (Publisher.DoesNotExist, CustomUser.DoesNotExist):
            return Response({
                'error': f'{subscription_type.title()} not found.'
            }, status=status.HTTP_404_NOT_FOUND)
    
    def delete(self, request):
        """
        Unsubscribe from a publisher or journalist.
        Expected payload: {'type': 'publisher'|'journalist', 'id': int}
        """
        subscription_type = request.data.get('type')
        subscription_id = request.data.get('id')
        
        if not subscription_type or not subscription_id:
            return Response({
                'error': 'Both type and id are required.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            if subscription_type == 'publisher':
                publisher = Publisher.objects.get(id=subscription_id)
                request.user.subscribed_publishers.remove(publisher)
                return Response({
                    'message': f'Successfully unsubscribed from {publisher.name}.'
                }, status=status.HTTP_200_OK)
            
            elif subscription_type == 'journalist':
                journalist = CustomUser.objects.get(id=subscription_id, role='journalist')
                request.user.subscribed_journalists.remove(journalist)
                return Response({
                    'message': f'Successfully unsubscribed from {journalist.get_full_name() or journalist.username}.'
                }, status=status.HTTP_200_OK)
            
            else:
                return Response({
                    'error': 'Invalid subscription type. Use "publisher" or "journalist".'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        except (Publisher.DoesNotExist, CustomUser.DoesNotExist):
            return Response({
                'error': f'{subscription_type.title()} not found.'
            }, status=status.HTTP_404_NOT_FOUND)


# Legacy API views for backward compatibility
class ArticleListAPIView(SubscriptionBasedArticleListAPIView):
    """Legacy view - redirects to enhanced subscription-based API."""
    pass


class NewsletterListAPIView(NewsletterSubscriptionAPIView):
    """Legacy view - redirects to enhanced newsletter subscription API."""
    pass