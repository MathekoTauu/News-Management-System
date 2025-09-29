from django.contrib.auth import views as auth_views
from django.contrib import admin
from django.urls import path, include

from news.views import dashboard_view
from news.views import profile_view
from core.views import register_view

# Custom logout view that accepts GET requests
class CustomLogoutView(auth_views.LogoutView):
    http_method_names = ['get', 'post']

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', CustomLogoutView.as_view(), name='logout'),
    path('register/', register_view, name='register'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('profile/', profile_view, name='profile'),
    path('', include('news.urls')),
]
