from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views



urlpatterns = [
    path('', auth_views.LoginView.as_view(template_name='login.html'), name='login'),  
    path('home/', views.home, name="home"), 
    path('start_recognition/', views.start_recognition, name='start_recognition'),
    path('video_feed/', views.video_feed, name='video_feed'),
    path('stop_recognition/', views.stop_recognition, name='stop_recognition'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('set_password/', views.set_password, name='set_password'),
] 