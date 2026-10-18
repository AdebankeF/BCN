from django.urls import path

from . import views

urlpatterns = [
    path('join/', views.talent_opt_in, name='talent_opt_in'),
    path('toggle/', views.talent_toggle, name='talent_toggle'),
    path('intro/<str:token>/<str:answer>/', views.introduction_respond, name='talent_intro_respond'),
    path('reconfirm/<str:token>/<str:action>/', views.reconfirm, name='talent_reconfirm'),
]
