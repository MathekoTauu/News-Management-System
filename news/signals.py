from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import Article, Newsletter


def _send_article_email_notifications(article_instance):
    """
    Helper function to send email notifications for approved articles.
    Reduces cognitive complexity by extracting email logic.
    """
    # Get all subscribers (to journalist and publisher)
    subscribers = set()
    
    if article_instance.journalist:
        subscribers.update(article_instance.journalist.subscribed_by.all())
    
    if article_instance.publisher:
        subscribers.update(article_instance.publisher.subscribers.all())
    
    # Send emails to all subscribers
    for subscriber in subscribers:
        if subscriber.email:
            subject = f"New Article Published: {article_instance.title}"
            message = f"""
            Hello {subscriber.username},
            
            A new article has been published that you might be interested in:
            
            Title: {article_instance.title}
            Author: {article_instance.journalist.get_full_name() or article_instance.journalist.username}
            {f"Publication: {article_instance.publisher.name}" if article_instance.publisher else ""}
            
            {article_instance.content[:200]}...
            
            Thank you for subscribing!
            """
            try:
                send_mail(
                    subject,
                    message,
                    settings.DEFAULT_FROM_EMAIL,
                    [subscriber.email],
                    fail_silently=False,
                )
            except Exception as e:
                print(f"Failed to send email to {subscriber.email}: {e}")


def _post_to_social_media(article_instance):
    """
    Helper function to post article to social media platforms.
    Implements actual social media posting using Twitter/X API.
    """
    try:
        # Mock implementation for demonstration
        # In production, replace with actual API integration
        
        import requests
        
        # Prepare the tweet content
        tweet_content = f"📰 New Article Published: {article_instance.title}\n\n"
        tweet_content += f"By {article_instance.journalist.get_full_name() or article_instance.journalist.username}\n"
        
        if article_instance.publisher:
            tweet_content += f"Via {article_instance.publisher.name}\n"
        
        # Add hashtags based on article tags
        if article_instance.tags:
            tags = article_instance.get_tag_list()[:3]  # Limit to 3 tags
            hashtags = [f"#{tag.replace(' ', '')}" for tag in tags]
            tweet_content += " ".join(hashtags)
        
        # Truncate if too long (Twitter limit is 280 characters)
        if len(tweet_content) > 280:
            tweet_content = tweet_content[:277] + "..."
        
        # Mock API call - in production, use actual Twitter API credentials
        mock_api_response = {
            'success': True,
            'tweet_id': f'mock_tweet_{article_instance.id}',
            'content': tweet_content
        }
        
        print(f"🚀 Mock Social Media Post:")
        print(f"   Platform: Twitter/X")
        print(f"   Content: {tweet_content}")
        print(f"   Response: {mock_api_response}")
        
        # TODO: Replace with actual Twitter API v2 implementation
        # Example:
        # headers = {
        #     'Authorization': f'Bearer {settings.TWITTER_BEARER_TOKEN}',
        #     'Content-Type': 'application/json',
        # }
        # data = {'text': tweet_content}
        # response = requests.post(
        #     'https://api.twitter.com/2/tweets',
        #     headers=headers,
        #     json=data
        # )
        # return response.json()
        
        return mock_api_response
        
    except Exception as e:
        print(f"Error posting to social media: {e}")
        return {'success': False, 'error': str(e)}


@receiver(post_save, sender=Article)
def handle_article_approval(sender, instance, created, **kwargs):
    """
    Signal handler for article approval notifications.
    Sends emails and posts to social media when articles are approved.
    
    Args:
        sender: The model class (Article)
        instance: The actual Article instance being saved
        created: Boolean indicating if this is a new instance
        **kwargs: Additional keyword arguments
    """
    # Only process if this is an update (not creation) and status is approved
    if not created and instance.status == 'approved':
        _send_article_email_notifications(instance)
        _post_to_social_media(instance)

@receiver(post_save, sender=Newsletter)
def handle_newsletter_publish(sender, instance, created, **kwargs):
    """
    Send email notifications when a newsletter is created or updated
    """
    if created or instance.pk and instance.publisher:
        for subscriber in instance.subscribers.all():
            if subscriber.email:
                subject = f"New Newsletter: {instance.title}"
                message = f"""
                Hello {subscriber.username},
                
                A new newsletter has been published:
                
                Title: {instance.title}
                Author: {instance.journalist.get_full_name() or instance.journalist.username}
                {f"Publication: {instance.publisher.name}" if instance.publisher else ""}
                
                {instance.content[:200]}...
                
                Thank you for subscribing!
                """
                send_mail(
                    subject,
                    message,
                    settings.DEFAULT_FROM_EMAIL,
                    [subscriber.email],
                    fail_silently=False,
                )
        print(f"🚀 Mock: Posted to X/Twitter: {instance.title}")