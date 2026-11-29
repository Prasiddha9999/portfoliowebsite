"""
URL configuration for portfolio project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('main.urls')),
]

# Serve static and media files using custom views
from django.urls import re_path
from main.views import serve_static, serve_media, shared_page

# Custom static file serving for production
urlpatterns += [
    re_path(r'^static/(?P<path>.*)$', serve_static, name='serve_static'),
    re_path(r'^media/(?P<path>.*)$', serve_media, name='serve_media'),
    # Must stay last: uploaded HTML pages at /<name> (see main.models.SharedPage).
    re_path(r'^(?P<name>[a-z0-9]+(?:-[a-z0-9]+)*)/?$', shared_page, name='shared_page'),
]
