from django.urls import path
from . import views
from django.shortcuts import render

def test_form(request):
    return render(request, 'main/test_form.html')

urlpatterns = [
    path('', views.index, name='index'),
    path('manifest.json', views.manifest_json, name='manifest_json'),
    path('updates/', views.updates, name='updates'),
    path('updates/<int:post_id>/', views.post_detail, name='post_detail'),
    path('projects/', views.projects_page, name='projects'),
    path('robots.txt', views.robots_txt, name='robots_txt'),
    path('sitemap.xml', views.sitemap_xml, name='sitemap_xml'),
    path('services/', views.services, name='services'),
    path('thank-you/', views.thank_you, name='thank_you'),
    path('test-form/', test_form, name='test_form'),
    path('api/horoscope/<str:sign>/', views.horoscope_api, name='horoscope_api'),
    path('api/weather/', views.weather_api, name='weather_api'),
    path('api/convert-date/', views.convert_date_api, name='convert_date_api'),
    path('api/portfolio-data/', views.portfolio_data_api, name='portfolio_data_api'),
    path('api/chat/', views.chat_api, name='chat_api'),
    path('api/posts/<int:post_id>/like/', views.like_post, name='like_post'),
    path('api/posts/<int:post_id>/comment/', views.comment_post, name='comment_post'),
    path('api/posts/<int:post_id>/check-like/', views.check_post_like, name='check_post_like'),
]
