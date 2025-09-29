Django News Management System Documentation
=========================================

Welcome to the Django News Management System documentation.

This system provides a comprehensive news management platform with role-based access control,
article creation and approval workflows, publisher management, and social media integration.

.. toctree::
   :maxdepth: 2
   :caption: Contents:

   models
   views  
   urls
   api
   deployment

Features
--------

* **Role-Based Authentication**: Support for readers, journalists, and editors with appropriate permissions
* **Article Management**: Full CRUD operations with approval workflow
* **Publisher Management**: Organization and publisher relationship management  
* **Social Media Integration**: Automatic posting to Twitter with Tweepy
* **Rich Text Editing**: CKEditor integration for article content
* **Dashboard Interface**: Role-specific dashboards with statistics and quick actions
* **Responsive Design**: Bootstrap 5 with modern UI components

User Roles
----------

Reader
~~~~~~
* View published articles
* Subscribe to publishers and journalists
* Access basic dashboard with reading statistics

Journalist  
~~~~~~~~~~
* Create and edit own articles
* Submit articles for editor approval
* Manage draft content
* View own article statistics

Editor
~~~~~~
* Approve/reject article submissions
* Manage publishers and assignments
* Full article management capabilities
* Access social media posting features
* System oversight and user management

Technical Stack
---------------

* **Framework**: Django 5.2.6
* **Database**: SQLite (development), supports MySQL/MariaDB
* **Frontend**: Bootstrap 5, Font Awesome icons
* **Rich Text**: CKEditor
* **API**: Django REST Framework
* **Social Media**: Tweepy for Twitter integration
* **Authentication**: Custom user model with role-based permissions

Quick Start
-----------

1. Install requirements::

    pip install -r requirements.txt

2. Run migrations::

    python manage.py migrate

3. Create superuser::

    python manage.py createsuperuser

4. Set up user groups::

    python manage.py setup_groups

5. Run development server::

    python manage.py runserver

The application will be available at http://127.0.0.1:8000/

Indices and tables
==================

* :ref:`genindex`
* :ref:`modindex`
* :ref:`search`