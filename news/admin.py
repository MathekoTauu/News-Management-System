# news/admin.py
from django.contrib import admin
from .models import Publisher, Article, Newsletter


@admin.register(Publisher)
class PublisherAdmin(admin.ModelAdmin):
    list_display = ['name', 'description']
    filter_horizontal = ['editors']
    search_fields = ['name']

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # Editors see all publishers, journalists/readers see only those they manage/subscribe
        if request.user.role == 'editor':
            return qs
        return qs.filter(editors=request.user)


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ['title', 'journalist', 'publisher', 'status', 'created_at']
    list_filter = ['status', 'created_at', 'publisher']
    search_fields = ['title', 'content']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        (None, {'fields': ('title', 'content')}),
        ('Metadata', {'fields': ('status', 'journalist', 'publisher')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # Editors see all articles, journalists see only their own
        if request.user.role == 'editor':
            return qs
        elif request.user.role == 'journalist':
            return qs.filter(journalist=request.user)
        return qs.none()



@admin.register(Newsletter)
class NewsletterAdmin(admin.ModelAdmin):
    list_display = ['title', 'journalist', 'publisher', 'created_at']
    list_filter = ['created_at', 'publisher']
    search_fields = ['title', 'content']
    readonly_fields = ['created_at', 'updated_at']
    filter_horizontal = ['subscribers']

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # Editors see all newsletters, journalists see only their own
        if request.user.role == 'editor':
            return qs
        elif request.user.role == 'journalist':
            return qs.filter(journalist=request.user)
        return qs.none()