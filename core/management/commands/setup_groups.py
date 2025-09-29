# core/management/commands/setup_groups.py
from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from news.models import Article, Newsletter, Publisher


class Command(BaseCommand):
    help = 'Creates initial groups with appropriate permissions for all user roles'

    def handle(self, *args, **options):
        """
        Create and configure user groups with proper permissions.
        Sets up Reader, Journalist, and Editor groups with role-specific permissions.
        """
        # Create Groups
        reader_group, _ = Group.objects.get_or_create(name='Readers')
        journalist_group, _ = Group.objects.get_or_create(name='Journalists')
        editor_group, _ = Group.objects.get_or_create(name='Editors')

        # Clear existing permissions to ensure clean setup
        reader_group.permissions.clear()
        journalist_group.permissions.clear()
        editor_group.permissions.clear()

        # READERS: Can only view articles and newsletters
        reader_permissions = [
            'view_article',
            'view_newsletter',
            'view_publisher',
        ]
        
        for perm_codename in reader_permissions:
            try:
                perm = Permission.objects.get(codename=perm_codename)
                reader_group.permissions.add(perm)
                self.stdout.write(f"Added {perm_codename} to Readers group")
            except Permission.DoesNotExist:
                self.stdout.write(
                    self.style.WARNING(f"Permission {perm_codename} not found")
                )

        # JOURNALISTS: Can create, view, update, and delete articles and newsletters
        journalist_permissions = [
            'add_article',
            'view_article', 
            'change_article',
            'delete_article',
            'add_newsletter',
            'view_newsletter',
            'change_newsletter',
            'delete_newsletter',
            'view_publisher',
        ]
        
        for perm_codename in journalist_permissions:
            try:
                perm = Permission.objects.get(codename=perm_codename)
                journalist_group.permissions.add(perm)
                self.stdout.write(f"Added {perm_codename} to Journalists group")
            except Permission.DoesNotExist:
                self.stdout.write(
                    self.style.WARNING(f"Permission {perm_codename} not found")
                )

        # EDITORS: Can view, update, and delete articles and newsletters (including approval)
        editor_permissions = [
            'view_article',
            'change_article',
            'delete_article',
            'view_newsletter',
            'change_newsletter', 
            'delete_newsletter',
            'add_publisher',
            'view_publisher',
            'change_publisher',
            'delete_publisher',
        ]
        
        for perm_codename in editor_permissions:
            try:
                perm = Permission.objects.get(codename=perm_codename)
                editor_group.permissions.add(perm)
                self.stdout.write(f"Added {perm_codename} to Editors group")
            except Permission.DoesNotExist:
                self.stdout.write(
                    self.style.WARNING(f"Permission {perm_codename} not found")
                )

        # Create custom permissions for article approval workflow
        self._create_custom_permissions()

        self.stdout.write(
            self.style.SUCCESS(
                'Successfully created and configured groups:\n'
                '- Readers: Can view articles and newsletters\n'
                '- Journalists: Can create, view, update, and delete articles and newsletters\n'
                '- Editors: Can view, update, delete all content and approve articles'
            )
        )

    def _create_custom_permissions(self):
        """Create custom permissions for article approval workflow."""
        article_ct = ContentType.objects.get_for_model(Article)
        
        # Custom permission for approving articles
        approve_perm, created = Permission.objects.get_or_create(
            codename='approve_article',
            name='Can approve articles',
            content_type=article_ct,
        )
        
        if created:
            self.stdout.write("Created custom permission: approve_article")
        
        # Assign approval permission to editors
        editor_group = Group.objects.get(name='Editors')
        editor_group.permissions.add(approve_perm)
        
        # Custom permission for publishing articles
        publish_perm, created = Permission.objects.get_or_create(
            codename='publish_article',
            name='Can publish articles',
            content_type=article_ct,
        )
        
        if created:
            self.stdout.write("Created custom permission: publish_article")
        
        # Assign publish permission to editors
        editor_group.permissions.add(publish_perm)