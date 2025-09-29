from rest_framework import serializers
from .models import Article, Publisher, Newsletter
from core.models import CustomUser


class PublisherSerializer(serializers.ModelSerializer):
    """
    Serializer for Publisher model with additional computed fields.
    """
    articles_count = serializers.SerializerMethodField()
    subscribers_count = serializers.SerializerMethodField()
    editors = serializers.StringRelatedField(many=True, read_only=True)
    journalists = serializers.StringRelatedField(many=True, read_only=True)
    
    class Meta:
        model = Publisher
        fields = [
            'id', 'name', 'description', 'website', 'email', 
            'established_date', 'created_at', 'updated_at',
            'articles_count', 'subscribers_count', 'editors', 'journalists'
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def get_articles_count(self, obj):
        """Return count of published articles for this publisher."""
        return obj.get_published_articles_count()
    
    def get_subscribers_count(self, obj):
        """Return total number of subscribers to this publisher."""
        return obj.get_total_subscribers_count()


class JournalistSerializer(serializers.ModelSerializer):
    """
    Serializer for journalist users with article statistics.
    """
    full_name = serializers.SerializerMethodField()
    published_articles_count = serializers.SerializerMethodField()
    subscribers_count = serializers.SerializerMethodField()
    
    class Meta:
        model = CustomUser
        fields = [
            'id', 'username', 'full_name', 'email', 
            'published_articles_count', 'subscribers_count'
        ]
    
    def get_full_name(self, obj):
        """Return full name or username if not available."""
        return obj.get_full_name() or obj.username
    
    def get_published_articles_count(self, obj):
        """Return count of published articles by this journalist."""
        return obj.authored_articles.filter(status='published').count()
    
    def get_subscribers_count(self, obj):
        """Return number of users subscribed to this journalist."""
        return obj.subscribed_by.count()


class ArticleSerializer(serializers.ModelSerializer):
    """
    Enhanced serializer for Article model with comprehensive data.
    """
    journalist = JournalistSerializer(read_only=True)
    publisher = PublisherSerializer(read_only=True)
    approved_by = serializers.SerializerMethodField()
    tag_list = serializers.SerializerMethodField()
    reading_time = serializers.SerializerMethodField()
    is_recent = serializers.SerializerMethodField()
    
    class Meta:
        model = Article
        fields = [
            'id', 'title', 'content', 'summary', 'status',
            'created_at', 'updated_at', 'published_at', 'approved_at',
            'journalist', 'publisher', 'approved_by',
            'tags', 'tag_list', 'featured', 'reading_time', 'is_recent',
            'rejection_reason'
        ]
        read_only_fields = [
            'created_at', 'updated_at', 'approved_at', 'published_at'
        ]
    
    def get_approved_by(self, obj):
        """Return information about the editor who approved the article."""
        if obj.approved_by:
            return {
                'id': obj.approved_by.id,
                'username': obj.approved_by.username,
                'full_name': obj.approved_by.get_full_name() or obj.approved_by.username
            }
        return None
    
    def get_tag_list(self, obj):
        """Return tags as a list instead of comma-separated string."""
        return obj.get_tag_list()
    
    def get_reading_time(self, obj):
        """Estimate reading time in minutes based on content length."""
        if obj.content:
            # Rough estimate: 200 words per minute
            word_count = len(obj.content.split())
            reading_time = max(1, round(word_count / 200))
            return reading_time
        return 1
    
    def get_is_recent(self, obj):
        """Check if article was published within the last 7 days."""
        if obj.published_at:
            from django.utils import timezone
            from datetime import timedelta
            return obj.published_at >= timezone.now() - timedelta(days=7)
        return False


class NewsletterSerializer(serializers.ModelSerializer):
    """
    Enhanced serializer for Newsletter model.
    """
    journalist = JournalistSerializer(read_only=True)
    publisher = PublisherSerializer(read_only=True)
    subscribers_count = serializers.SerializerMethodField()
    is_subscribed = serializers.SerializerMethodField()
    
    class Meta:
        model = Newsletter
        fields = [
            'id', 'title', 'content', 'created_at', 'updated_at',
            'journalist', 'publisher', 'subscribers_count', 'is_subscribed'
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def get_subscribers_count(self, obj):
        """Return count of subscribers to this newsletter."""
        return obj.subscribers.count()
    
    def get_is_subscribed(self, obj):
        """Check if current user is subscribed to this newsletter."""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.subscribers.filter(id=request.user.id).exists()
        return False


class SubscriptionSerializer(serializers.Serializer):
    """
    Serializer for subscription management API requests.
    """
    type = serializers.ChoiceField(choices=['publisher', 'journalist'])
    id = serializers.IntegerField(min_value=1)
    
    def validate(self, data):
        """
        Validate that the specified publisher/journalist exists.
        """
        subscription_type = data['type']
        subscription_id = data['id']
        
        try:
            if subscription_type == 'publisher':
                Publisher.objects.get(id=subscription_id)
            elif subscription_type == 'journalist':
                CustomUser.objects.get(id=subscription_id, role='journalist')
        except (Publisher.DoesNotExist, CustomUser.DoesNotExist):
            raise serializers.ValidationError(
                f"{subscription_type.title()} with id {subscription_id} does not exist."
            )
        
        return data
    journalist = serializers.StringRelatedField()
    publisher = PublisherSerializer(read_only=True)
    subscribers = serializers.StringRelatedField(many=True)

    class Meta:
        model = Newsletter
        fields = ['id', 'title', 'content', 'created_at', 'journalist', 'publisher', 'subscribers']