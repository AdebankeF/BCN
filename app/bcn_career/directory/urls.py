from django.urls import path

from . import views

urlpatterns = [
    path('', views.directory_view, name='employer_directory'),
    path('suggest/', views.suggest_view, name='directory_suggest'),
]
