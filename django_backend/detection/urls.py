from django.urls import path
from . import views

urlpatterns = [
    path('api/statistics/', views.get_statistics, name='get_statistics'),
    path('api/detect/', views.detect_garbage, name='detect_garbage'),
    path('api/cases/open', views.get_open_cases, name='get_open_cases'),
    # RAG Chatbot API
    path('api/chatbot/', views.ChatView.as_view(), name='chatbot'),
]
