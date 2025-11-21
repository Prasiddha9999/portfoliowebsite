# 🚀 Complete Setup Guide for Portfolio Website

This guide will help you set up your portfolio website with all the new features after hosting it again.

## 📋 Prerequisites

Before starting, make sure you have:
- Python 3.9 or higher installed
- pip (Python package manager)
- Access to your hosting server (SSH/FTP)
- A Google API key (for chat functionality - optional but recommended)

---

## 🔧 Step 1: Install Python Dependencies

### On Local Machine (for testing):
```bash
# Navigate to your project directory
cd /path/to/Portfolio

# Create virtual environment (if not already created)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install all required packages
pip install -r requirements.txt
```

### On Production Server:
```bash
# SSH into your server
ssh user@your-server.com

# Navigate to project directory
cd /path/to/your/portfolio

# Activate virtual environment (if using one)
source venv/bin/activate  # or your venv path

# Install/upgrade dependencies
pip install -r requirements.txt --upgrade
```

### Required Packages (from requirements.txt):
- **Django>=4.2.0** - Web framework
- **Pillow>=11.0.0** - Image processing
- **requests>=2.31.0** - HTTP requests
- **beautifulsoup4>=4.12.0** - Web scraping
- **google-adk>=0.1.0** - Google Agent Development Kit
- **google-generativeai>=0.3.0** - Google Generative AI

---

## 🗄️ Step 2: Database Setup

### Run Migrations (IMPORTANT!)
This will create all the new database tables for your new features:

```bash
# Make sure you're in the project root directory
python manage.py migrate
```

This will apply all migrations including:
- ✅ Contact messages
- ✅ Education, Experience, Projects
- ✅ About section
- ✅ Daily Horoscope
- ✅ Personal Info, Skills, Services
- ✅ Site Configuration
- ✅ Expertise
- ✅ Chat Configuration (NEW)
- ✅ Interests (NEW)
- ✅ Posts, Comments, Likes (NEW)

### Create Superuser (if you don't have one):
```bash
python manage.py createsuperuser
```
Follow the prompts to create an admin account.

---

## 📁 Step 3: Collect Static Files

This is **CRITICAL** for production! It collects all CSS, JS, and admin files:

```bash
python manage.py collectstatic --noinput
```

This will:
- Copy all static files to `staticfiles/` directory
- Include Django admin static files
- Prepare files for production serving

---

## ⚙️ Step 4: Configure Settings

### Update `Portfolio/settings.py`:

1. **Set DEBUG = False for production:**
```python
DEBUG = False  # Change from True to False
```

2. **Update ALLOWED_HOSTS:**
```python
ALLOWED_HOSTS = ['regmicode.com', 'www.regmicode.com', '127.0.0.1', 'localhost']
# Remove '*' in production for security
```

3. **Optional: Add Google API Key for Chat (if using chat feature):**
```python
# Add at the end of settings.py
GOOGLE_API_KEY = os.environ.get('GOOGLE_API_KEY', '')
```

Then set the environment variable on your server:
```bash
export GOOGLE_API_KEY='your-api-key-here'
```

---

## 🆕 Step 5: New Features Setup

### A. Chat Feature (Google Generative AI)
The chat widget allows visitors to ask questions about your portfolio.

**Setup:**
1. Get a Google API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Set it as an environment variable (see Step 4.3)
3. Configure chat settings in Django Admin:
   - Go to `/admin/main/chatconfiguration/`
   - Create or edit chat configuration
   - Set header text, description, first message
   - Upload agent photo (optional)
   - Set primary color

### B. Posts/Updates Feature (Social Media Style)
Add posts with images, comments, and likes.

**Setup:**
1. Go to `/admin/main/post/`
2. Create posts with:
   - Image (optional)
   - Content text
   - Set `is_active = True` to show on website

### C. Interests Feature
Display your personal interests and hobbies.

**Setup:**
1. Go to `/admin/main/interest/`
2. Add interests with:
   - Title (e.g., "Traveling", "KFC")
   - Category
   - Description (optional)
   - Font Awesome icon class
   - Set display order

### D. Daily Horoscope
Manage daily horoscope predictions.

**Setup:**
1. Go to `/admin/main/dailyhoroscope/`
2. Add horoscopes for each zodiac sign
3. Set date, description, lucky numbers, colors, etc.

---

## 📝 Step 6: Populate Initial Data (Optional)

If you want to populate sample data:

```bash
# Populate basic data (Education, Experience, Projects, etc.)
python manage.py populate_data

# Populate horoscopes
python manage.py populate_horoscopes

# Populate interests
python manage.py populate_interests

# Populate dynamic data (Personal Info, Skills, Services, etc.)
python manage.py populate_dynamic_data
```

---

## 🌐 Step 7: Server Configuration

### For Apache (.htaccess):
Create or update `.htaccess` in your project root:

```apache
RewriteEngine On

# Handle Django static files
RewriteRule ^static/(.*)$ /staticfiles/$1 [L]
RewriteRule ^media/(.*)$ /media/$1 [L]

# Handle Django app
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{REQUEST_FILENAME} !-d
RewriteRule ^(.*)$ /passenger_wsgi.py/$1 [QSA,L]
```

### For Nginx:
```nginx
location /static/ {
    alias /path/to/your/project/staticfiles/;
    expires 30d;
    add_header Cache-Control "public, immutable";
}

location /media/ {
    alias /path/to/your/project/media/;
    expires 30d;
    add_header Cache-Control "public, immutable";
}

location / {
    proxy_pass http://127.0.0.1:8000;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
}
```

### File Permissions:
```bash
# Set proper permissions
chmod -R 755 staticfiles/
chmod -R 755 media/
chmod 644 db.sqlite3  # If using SQLite
```

---

## ✅ Step 8: Verification Checklist

Before going live, verify:

- [ ] All dependencies installed (`pip list` shows all packages)
- [ ] Migrations applied (`python manage.py showmigrations` - all marked [X])
- [ ] Static files collected (`ls staticfiles/` shows admin/, css/, js/ folders)
- [ ] Superuser created (can login to `/admin/`)
- [ ] DEBUG = False in production
- [ ] ALLOWED_HOSTS configured correctly
- [ ] File permissions set correctly
- [ ] Server configured to serve static/media files
- [ ] Database accessible and working
- [ ] Test the website: Visit your domain and check:
  - [ ] Homepage loads
  - [ ] CSS/JS files load (check browser console)
  - [ ] Images display correctly
  - [ ] Admin panel accessible
  - [ ] Contact form works
  - [ ] New features (chat, posts) work

---

## 🔍 Troubleshooting

### Static Files Not Loading?
```bash
# Re-collect static files
python manage.py collectstatic --noinput

# Check permissions
chmod -R 755 staticfiles/

# Verify files exist
ls -la staticfiles/css/
ls -la staticfiles/js/
```

### Database Errors?
```bash
# Check migration status
python manage.py showmigrations

# Apply missing migrations
python manage.py migrate

# If issues persist, check database file permissions
chmod 644 db.sqlite3
```

### Import Errors?
```bash
# Verify all packages installed
pip install -r requirements.txt --upgrade

# Check Python version (should be 3.9+)
python --version
```

### Chat Feature Not Working?
1. Verify Google API key is set: `echo $GOOGLE_API_KEY`
2. Check API key is valid
3. Ensure `google-generativeai` and `google-adk` are installed
4. Check browser console for JavaScript errors

---

## 📦 Quick Setup Script

For quick setup, you can run these commands in sequence:

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run migrations
python manage.py migrate

# 3. Collect static files
python manage.py collectstatic --noinput

# 4. Create superuser (interactive)
python manage.py createsuperuser

# 5. (Optional) Populate data
python manage.py populate_data
python manage.py populate_dynamic_data
```

---

## 🎯 New Features Summary

Your portfolio now includes:

1. **Chat Widget** - AI-powered chat using Google Generative AI
2. **Posts/Updates** - Social media style posts with images
3. **Comments & Likes** - Interactive engagement on posts
4. **Interests** - Display personal interests and hobbies
5. **Daily Horoscope** - Manage horoscope predictions
6. **Enhanced Admin** - Better content management for all features

---

## 📞 Need Help?

If you encounter issues:
1. Check server error logs
2. Verify all files uploaded correctly
3. Ensure Python/Django versions match requirements
4. Test static file URLs directly (e.g., `/static/css/style.css`)
5. Check browser console for JavaScript errors

---

**Your portfolio is now ready with all new features! 🎉**

