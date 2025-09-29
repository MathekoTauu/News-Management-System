Models Documentation
===================

This section documents the data models used in the Django News Management System.

Core Models
-----------

CustomUser Model
~~~~~~~~~~~~~~~~

.. autoclass:: core.models.CustomUser
   :members:
   :undoc-members:
   :show-inheritance:

The CustomUser model extends Django's AbstractUser to provide role-based authentication.

**Role Types:**
* `reader` - Can view published content and subscribe to publishers
* `journalist` - Can create articles and manage own content  
* `editor` - Can approve articles and manage publishers

**Key Features:**
* Role-based permissions and access control
* Publisher and journalist subscription system
* Integration with Django's built-in authentication

News Models
-----------

Article Model
~~~~~~~~~~~~~

.. autoclass:: news.models.Article
   :members:
   :undoc-members:
   :show-inheritance:

The Article model represents news articles with rich content and workflow management.

**Article Workflow:**
1. `draft` - Initial creation state, visible only to author
2. `submitted` - Submitted for editor review
3. `approved` - Approved by editor, ready for publishing
4. `published` - Live and visible to all users
5. `rejected` - Rejected by editor with feedback

**Key Features:**
* Rich text content with CKEditor integration
* Author assignment and publisher association
* Status-based workflow with approval process
* Automatic timestamping for creation and updates
* Social media posting integration

Publisher Model
~~~~~~~~~~~~~~~

.. autoclass:: news.models.Publisher
   :members:
   :undoc-members:
   :show-inheritance:

The Publisher model represents media organizations and news outlets.

**Features:**
* Organization details (name, description, website, email)
* Editor and journalist assignments
* Establishment date tracking
* Article association and management

Newsletter Model
~~~~~~~~~~~~~~~~

.. autoclass:: news.models.Newsletter
   :members:
   :undoc-members:
   :show-inheritance:

The Newsletter model manages email newsletters and subscriber lists.

**Features:**
* Newsletter creation and content management
* Subscriber management
* Publication scheduling
* Integration with article content

Model Relationships
------------------

**User-Article Relationship:**
* One-to-Many: User (journalist) -> Articles
* Users can create multiple articles
* Articles have single author (journalist)

**Publisher-Article Relationship:**
* One-to-Many: Publisher -> Articles  
* Publishers can have multiple articles
* Articles can be associated with one publisher

**User-Publisher Subscriptions:**
* Many-to-Many: Users <-> Publishers
* Users can subscribe to multiple publishers
* Publishers can have multiple subscribers

**Editor-Publisher Assignment:**
* Many-to-Many: Users (editors) <-> Publishers
* Editors can manage multiple publishers
* Publishers can have multiple editors

Database Schema
---------------

The system uses Django's built-in ORM with the following key tables:

* `core_customuser` - Extended user model with roles
* `news_article` - Article content and metadata
* `news_publisher` - Publisher organization details
* `news_newsletter` - Newsletter management
* Relationship tables for many-to-many associations

**Indexes and Performance:**
* Database indexes on frequently queried fields
* Optimized queries with select_related and prefetch_related
* Pagination for large result sets