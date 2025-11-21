# ✅ Quick Setup Checklist

Use this checklist when setting up your portfolio on a new server or after adding new features.

## 🚀 Quick Setup (5 Steps)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```
**Check:** `pip list` shows Django, Pillow, requests, beautifulsoup4, google-adk, google-generativeai

### 2. Run Database Migrations
```bash
python manage.py migrate
```
**Check:** All migrations show `[X]` when running `python manage.py showmigrations`

### 3. Collect Static Files
```bash
python manage.py collectstatic --noinput
```
**Check:** `staticfiles/` folder contains `admin/`, `css/`, `js/` folders

### 4. Create Admin User
```bash
python manage.py createsuperuser
```
**Check:** Can login at `/admin/`

### 5. Configure Settings
- [ ] Set `DEBUG = False` in `Portfolio/settings.py`
- [ ] Update `ALLOWED_HOSTS` with your domain
- [ ] (Optional) Set `GOOGLE_API_KEY` environment variable for chat

---

## 🆕 New Features to Configure

### Chat Widget
- [ ] Go to `/admin/main/chatconfiguration/`
- [ ] Create/edit chat configuration
- [ ] Set header text, description, first message
- [ ] (Optional) Upload agent photo

### Posts Feature
- [ ] Go to `/admin/main/post/`
- [ ] Create posts with content and images
- [ ] Set `is_active = True` to display

### Interests
- [ ] Go to `/admin/main/interest/`
- [ ] Add your interests with icons

### Other Content
- [ ] Personal Info: `/admin/main/personalinfo/`
- [ ] Skills: `/admin/main/skill/`
- [ ] Services: `/admin/main/service/`
- [ ] Projects: `/admin/main/project/`
- [ ] Education: `/admin/main/education/`
- [ ] Experience: `/admin/main/experience/`

---

## 🔍 Final Verification

- [ ] Website loads at your domain
- [ ] CSS/JS files load (no 404 errors in browser console)
- [ ] Images display correctly
- [ ] Admin panel works
- [ ] Contact form submits successfully
- [ ] Chat widget appears (if configured)
- [ ] Posts section displays (if posts exist)

---

## ⚠️ Common Issues

| Issue | Solution |
|-------|----------|
| Static files 404 | Run `python manage.py collectstatic --noinput` |
| Database errors | Run `python manage.py migrate` |
| Import errors | Run `pip install -r requirements.txt --upgrade` |
| Permission denied | Run `chmod -R 755 staticfiles/ media/` |
| Chat not working | Check `GOOGLE_API_KEY` environment variable |

---

**Setup Complete! 🎉**

