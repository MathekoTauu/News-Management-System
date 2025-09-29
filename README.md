# Django News Management System

A comprehensive news management platform with role-based authentication, article creation and approval workflows, publisher management, and social media integration.

## 🚀 Features

### Core Functionality
- **Role-Based Authentication**: Support for readers, journalists, and editors with appropriate permissions
- **Article Management**: Full CRUD operations with approval workflow
- **Publisher Management**: Organization and publisher relationship management
- **Rich Text Editing**: CKEditor integration for article content
- **Social Media Integration**: Automatic posting to Twitter with Tweepy
- **Responsive Design**: Bootstrap 5 with modern UI components

### User Roles

#### 👤 Reader
- View published articles
- Subscribe to publishers and journalists
- Access basic dashboard with reading statistics

#### ✍️ Journalist
- Create and edit own articles
- Submit articles for editor approval
- Manage draft content
- View own article statistics

#### 📝 Editor
- Approve/reject article submissions
- Manage publishers and assignments
- Full article management capabilities
- Access social media posting features
- System oversight and user management

## 🛠️ Technical Stack

- **Framework**: Django 5.2.6
- **Database**: SQLite (development), supports MySQL/MariaDB
- **Frontend**: Bootstrap 5, Font Awesome icons
- **Rich Text**: CKEditor
- **API**: Django REST Framework
- **Social Media**: Tweepy for Twitter integration
- **Authentication**: Custom user model with role-based permissions
- **Documentation**: Sphinx with comprehensive API docs

## 📋 Prerequisites

- Python 3.8+
- pip (Python package manager)
- Git
- Virtual environment (recommended)

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone <your-repository-url>
cd news_project
```

### 2. Create Virtual Environment
```bash
python -m venv .venv
# On Windows:
.venv\\Scripts\\activate
# On macOS/Linux:
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Database Setup
```bash
python manage.py migrate
python manage.py setup_groups
python manage.py createsuperuser
```

### 5. Run Development Server
```bash
python manage.py runserver
```

The application will be available at http://127.0.0.1:8000/

## 🐳 Docker Deployment

### Using Docker Compose (Recommended)
```bash
# Build and run with Docker Compose
docker-compose up --build

# Run in background
docker-compose up -d

# Stop containers
docker-compose down
```

### Using Docker Only
```bash
# Build the image
docker build -t django-news-system .

# Run the container
docker run -p 8000:8000 django-news-system
```

## 📚 Documentation

Comprehensive documentation is available in the `/docs` directory:

- **Models Documentation**: Detailed information about data models and relationships
- **Views Documentation**: API endpoints and view class documentation
- **URLs Documentation**: Routing patterns and security considerations
- **Sphinx Documentation**: Auto-generated API documentation

To build Sphinx documentation:
```bash
cd docs
sphinx-build -b html . _build/html
```

## 🔐 Configuration

### Environment Variables

Create a `.env` file for sensitive settings:

```env
# Database Configuration
DATABASE_URL=sqlite:///db.sqlite3

# Social Media Integration
TWITTER_API_KEY=your_twitter_api_key
TWITTER_API_SECRET=your_twitter_api_secret
TWITTER_ACCESS_TOKEN=your_access_token
TWITTER_ACCESS_TOKEN_SECRET=your_access_token_secret

# Email Configuration
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your_email@gmail.com
EMAIL_HOST_PASSWORD=your_app_password
EMAIL_USE_TLS=True

# Security
SECRET_KEY=your_secret_key_here
DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1,your-domain.com
```

**Note**: Never commit sensitive information to version control. The above values should be obtained separately and configured in your deployment environment.

### Twitter API Setup

1. Create a Twitter Developer account at https://developer.twitter.com/
2. Create a new Twitter App
3. Generate API keys and access tokens
4. Add the credentials to your environment variables

## 🗂️ Project Structure

```
news_project/
├── core/                          # Core application with user model
│   ├── models.py                  # Custom user model with roles
│   ├── views.py                   # Authentication views
│   ├── admin.py                   # User administration
│   └── management/commands/       # Custom Django commands
├── news/                          # Main news application
│   ├── models.py                  # Article, Publisher, Newsletter models
│   ├── views.py                   # Article CRUD and dashboard views
│   ├── urls.py                    # URL routing
│   ├── admin.py                   # Content administration
│   └── social_media.py            # Twitter integration
├── templates/                     # HTML templates
│   ├── base.html                  # Base template with navigation
│   ├── dashboard/                 # Dashboard templates
│   ├── news/                      # Article and publisher templates
│   └── registration/              # Authentication templates
├── docs/                          # Sphinx documentation
├── requirements.txt               # Python dependencies
├── Dockerfile                     # Docker container configuration
├── docker-compose.yml             # Docker Compose orchestration
└── manage.py                      # Django management script
```

## 🧪 Testing

Run the test suite:
```bash
python manage.py test
```

Run specific tests:
```bash
python manage.py test news.test.ArticleAPITests
```

## 📊 Database Models

### Article Workflow
1. **Draft** - Initial creation state, visible only to author
2. **Submitted** - Submitted for editor review
3. **Approved** - Approved by editor, ready for publishing
4. **Published** - Live and visible to all users
5. **Rejected** - Rejected by editor with feedback

### Key Relationships
- User (journalist) → Articles (One-to-Many)
- Publisher → Articles (One-to-Many)
- Users ↔ Publishers (Many-to-Many subscriptions)
- Editors ↔ Publishers (Many-to-Many assignments)

## 🔒 Security Features

- **CSRF Protection**: All forms protected against CSRF attacks
- **Input Validation**: Comprehensive form and API validation
- **Role-Based Access Control**: Granular permissions by user role
- **Object-Level Permissions**: Users can only edit their own content
- **SQL Injection Prevention**: Django ORM with parameterized queries
- **XSS Protection**: Template auto-escaping and content sanitization

## 🚀 Deployment

### Production Checklist

1. **Security Settings**
   ```python
   DEBUG = False
   ALLOWED_HOSTS = ['your-domain.com']
   SECURE_SSL_REDIRECT = True
   SECURE_BROWSER_XSS_FILTER = True
   ```

2. **Database Configuration**
   - Use PostgreSQL or MySQL for production
   - Configure connection pooling
   - Set up database backups

3. **Static Files**
   ```bash
   python manage.py collectstatic
   ```

4. **Web Server**
   - Use Gunicorn with Nginx for production
   - Configure SSL certificates
   - Set up log rotation

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -m "Add feature description"`
4. Push to branch: `git push origin feature-name`
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 📞 Support

For support and questions:
- Create an issue in the repository
- Contact the development team
- Check the documentation in `/docs`

## 🔗 Links

- [Django Documentation](https://docs.djangoproject.com/)
- [Bootstrap 5 Documentation](https://getbootstrap.com/docs/5.0/)
- [CKEditor Documentation](https://ckeditor.com/docs/)
- [Tweepy Documentation](https://docs.tweepy.org/)
- [Docker Documentation](https://docs.docker.com/)

---

**Built with ❤️ using Django**