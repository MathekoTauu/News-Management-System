from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Publisher, Article

User = get_user_model()

class ArticleAPITests(APITestCase):
    def setUp(self):
        # Create test users
        self.reader = User.objects.create_user(
            username='reader', password='testpass123', role='reader'
        )
        self.journalist = User.objects.create_user(
            username='journalist', password='testpass123', role='journalist'
        )
        self.publisher = Publisher.objects.create(name='Test Publisher')
        
        # Create test article
        self.article = Article.objects.create(
            title='Test Article',
            content='Test content',
            status='approved',
            journalist=self.journalist,
            publisher=self.publisher
        )
    
    def test_api_authentication_required(self):
        """Test that API requires authentication"""
        url = reverse('api-article-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_api_returns_subscribed_articles(self):
        """Test that API returns only articles from user's subscriptions"""
        # Reader subscribes to journalist
        self.reader.subscribed_journalists.add(self.journalist)
        
        self.client.force_authenticate(user=self.reader)
        url = reverse('api-article-list')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], 'Test Article')