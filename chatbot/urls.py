from django.urls import path
from .views import views

urlpatterns = [
    path('', views.chatbot_view, name='chat_home'),
]