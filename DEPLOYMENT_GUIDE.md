# 🚀 Production Deployment Guide for regmicode.com

## 📋 Quick Fix for Static Files Issue

### Problem
- CSS, JS, and images not loading (404 errors)
- MIME type errors for static files
- Server returning HTML instead of static files

### ✅ Solution Steps

#### 1. **Upload Code to Server**
```bash
# Upload all files to your hosting server
# Make sure all files including static/ and media/ folders are uploaded
```

#### 2. **Install Dependencies**
```bash
pip install -r requirements.txt
```

#### 3. **Collect Static Files** (IMPORTANT!)
```bash
python manage.py collectstatic --noinput
```
Or run the helper script:
```bash
python collect_static.py
```

#### 4. **Run Database Migrations**
```bash
python manage.py migrate
```

#### 5. **Create Superuser**
```bash
python manage.py createsuperuser
```

### 🔧 Server Configuration

#### For Apache (.htaccess)
Create `.htaccess` in your root directory:
```apache
RewriteEngine On

# Handle Django static files
RewriteRule ^static/(.*)$ /staticfiles/$1 [L]
RewriteRule ^media/(.*)$ /media/$1 [L]

# Handle Django app
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{REQUEST_FILENAME} !-d
RewriteRule ^(.*)$ /index.py/$1 [QSA,L]
```

#### For Nginx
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
```

### 📁 Directory Structure After Deployment
```
your-project/
├── portfolio/
├── main/
├── static/          # Your source static files
├── staticfiles/     # Collected static files (created by collectstatic)
├── media/           # User uploaded files
├── manage.py
└── requirements.txt
```

### 🔍 Troubleshooting

#### Static Files Still Not Loading?
1. **Check file permissions:**
   ```bash
   chmod -R 755 staticfiles/
   chmod -R 755 media/
   ```

2. **Verify static files were collected:**
   ```bash
   ls -la staticfiles/
   # Should show css/, js/, admin/ folders
   ```

3. **Test static file access directly:**
   - Visit: `https://regmicode.com/static/css/style.css`
   - Should show CSS content, not 404

#### MIME Type Errors?
- Ensure your web server is configured to serve static files
- Check that `collectstatic` was run successfully
- Verify file permissions on staticfiles directory

### 🌐 Production Checklist
- ✅ DEBUG = False
- ✅ ALLOWED_HOSTS configured
- ✅ Static files collected
- ✅ Database migrated
- ✅ Superuser created
- ✅ File permissions set
- ✅ Web server configured

### 📞 Support
If issues persist:
1. Check server error logs
2. Verify all files uploaded correctly
3. Ensure Python/Django versions match
4. Test static file URLs directly

---
**Your portfolio should now load perfectly on regmicode.com! 🎉**
