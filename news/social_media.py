# news/social_media.py
"""
Social Media Integration Module
Handles posting to Twitter and other social platforms when articles are published.
"""

import tweepy
import logging
from django.conf import settings
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class TwitterIntegration:
    """
    Twitter API integration using Tweepy library.
    Handles authentication and posting of articles.
    """
    
    def __init__(self):
        self.api = None
        self.client = None
        self._initialize_twitter()
    
    def _initialize_twitter(self):
        """Initialize Twitter API clients with authentication."""
        try:
            # Check if Twitter credentials are configured
            consumer_key = getattr(settings, 'TWITTER_CONSUMER_KEY', None)
            consumer_secret = getattr(settings, 'TWITTER_CONSUMER_SECRET', None)
            access_token = getattr(settings, 'TWITTER_ACCESS_TOKEN', None)
            access_token_secret = getattr(settings, 'TWITTER_ACCESS_TOKEN_SECRET', None)
            bearer_token = getattr(settings, 'TWITTER_BEARER_TOKEN', None)
            
            if not all([consumer_key, consumer_secret, access_token, access_token_secret]):
                logger.warning("Twitter credentials not configured. Social media posting disabled.")
                return
            
            # Initialize API v1.1 client (for media upload)
            auth = tweepy.OAuthHandler(consumer_key, consumer_secret)
            auth.set_access_token(access_token, access_token_secret)
            self.api = tweepy.API(auth, wait_on_rate_limit=True)
            
            # Initialize API v2 client (for posting tweets)
            if bearer_token:
                self.client = tweepy.Client(
                    bearer_token=bearer_token,
                    consumer_key=consumer_key,
                    consumer_secret=consumer_secret,
                    access_token=access_token,
                    access_token_secret=access_token_secret,
                    wait_on_rate_limit=True
                )
            
            logger.info("Twitter API initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Twitter API: {str(e)}")
            self.api = None
            self.client = None
    
    def is_configured(self) -> bool:
        """Check if Twitter integration is properly configured."""
        return self.client is not None
    
    def create_article_tweet(self, article) -> str:
        """
        Create a tweet text for an article.
        
        Args:
            article: Article model instance
            
        Returns:
            str: Formatted tweet text
        """
        # Basic tweet format
        title = article.title[:100] + "..." if len(article.title) > 100 else article.title
        publisher_tag = f" #{article.publisher.name.replace(' ', '')}" if article.publisher else ""
        
        # Create hashtags
        hashtags = "#NewsUpdate #Breaking"
        
        # Construct tweet (Twitter limit is 280 characters)
        base_tweet = f"📰 {title}\n\n{hashtags}{publisher_tag}"
        
        # Add URL if available (would be actual article URL in production)
        # article_url = f"https://yourdomain.com/articles/{article.id}/"
        # base_tweet += f"\n\nRead more: {article_url}"
        
        # Ensure tweet doesn't exceed 280 characters
        if len(base_tweet) > 280:
            # Truncate title to fit
            max_title_length = 280 - len(base_tweet) + len(title) - 3
            title = title[:max_title_length] + "..."
            base_tweet = f"📰 {title}\n\n{hashtags}{publisher_tag}"
        
        return base_tweet
    
    def post_article_tweet(self, article) -> Dict[str, Any]:
        """
        Post a tweet about a published article.
        
        Args:
            article: Article model instance
            
        Returns:
            dict: Result with success status and details
        """
        if not self.is_configured():
            return {
                'success': False,
                'error': 'Twitter API not configured',
                'message': 'Twitter credentials are missing in settings'
            }
        
        try:
            tweet_text = self.create_article_tweet(article)
            
            # Post tweet using API v2
            response = self.client.create_tweet(text=tweet_text)
            
            logger.info(f"Successfully posted tweet for article {article.id}: {response.data['id']}")
            
            return {
                'success': True,
                'tweet_id': response.data['id'],
                'tweet_text': tweet_text,
                'message': f'Successfully posted to Twitter (ID: {response.data["id"]})'
            }
            
        except tweepy.Forbidden as e:
            logger.error(f"Twitter API forbidden error: {str(e)}")
            return {
                'success': False,
                'error': 'Twitter API access forbidden',
                'message': 'Check your Twitter API permissions and credentials'
            }
            
        except tweepy.TooManyRequests as e:
            logger.error(f"Twitter API rate limit exceeded: {str(e)}")
            return {
                'success': False,
                'error': 'Rate limit exceeded',
                'message': 'Twitter API rate limit reached. Please try again later.'
            }
            
        except Exception as e:
            logger.error(f"Failed to post tweet for article {article.id}: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'message': f'Failed to post to Twitter: {str(e)}'
            }
    
    def test_connection(self) -> Dict[str, Any]:
        """
        Test Twitter API connection.
        
        Returns:
            dict: Test result with success status and details
        """
        if not self.is_configured():
            return {
                'success': False,
                'error': 'Twitter API not configured',
                'message': 'Twitter credentials are missing in settings'
            }
        
        try:
            # Test by getting user information
            user = self.client.get_me()
            
            return {
                'success': True,
                'user_id': user.data.id,
                'username': user.data.username,
                'message': f'Successfully connected to Twitter as @{user.data.username}'
            }
            
        except Exception as e:
            logger.error(f"Twitter connection test failed: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'message': f'Twitter connection test failed: {str(e)}'
            }


class SocialMediaManager:
    """
    Main social media management class.
    Coordinates posting across multiple platforms.
    """
    
    def __init__(self):
        self.twitter = TwitterIntegration()
    
    def post_article_to_social_media(self, article) -> Dict[str, Any]:
        """
        Post article to all configured social media platforms.
        
        Args:
            article: Article model instance
            
        Returns:
            dict: Combined results from all platforms
        """
        results = {
            'twitter': None,
            'overall_success': False,
            'messages': []
        }
        
        # Post to Twitter
        if self.twitter.is_configured():
            twitter_result = self.twitter.post_article_tweet(article)
            results['twitter'] = twitter_result
            
            if twitter_result['success']:
                results['messages'].append(f"✅ Twitter: {twitter_result['message']}")
                results['overall_success'] = True
            else:
                results['messages'].append(f"❌ Twitter: {twitter_result['message']}")
        else:
            results['messages'].append("⚠️ Twitter: Not configured")
        
        # Future: Add other platforms (Facebook, LinkedIn, etc.)
        # results['facebook'] = self.facebook.post_article(article)
        # results['linkedin'] = self.linkedin.post_article(article)
        
        return results
    
    def test_all_connections(self) -> Dict[str, Any]:
        """
        Test connections to all configured social media platforms.
        
        Returns:
            dict: Test results for all platforms
        """
        results = {
            'twitter': self.twitter.test_connection(),
            'overall_success': False
        }
        
        # Check if at least one platform is working
        results['overall_success'] = any(
            result.get('success', False) 
            for result in results.values() 
            if isinstance(result, dict)
        )
        
        return results


# Global instance
social_media_manager = SocialMediaManager()


def post_article_to_social_media(article):
    """
    Convenience function to post article to social media.
    
    Args:
        article: Article model instance
        
    Returns:
        dict: Results from social media posting
    """
    return social_media_manager.post_article_to_social_media(article)


def test_social_media_connections():
    """
    Convenience function to test all social media connections.
    
    Returns:
        dict: Test results for all platforms
    """
    return social_media_manager.test_all_connections()