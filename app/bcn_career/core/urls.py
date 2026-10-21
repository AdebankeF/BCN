from django.urls import path
from . import password_reset, views

urlpatterns = [
    path('', views.landing, name='landing'),
    path('signup/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('forgot-password/', password_reset.ForgotPasswordView.as_view(), name='password_reset'),
    path('forgot-password/sent/', password_reset.ResetSentView.as_view(), name='password_reset_sent'),
    path('reset/<uidb64>/<token>/', password_reset.SetNewPasswordView.as_view(), name='password_reset_confirm'),
    path('reset/done/', password_reset.ResetCompleteView.as_view(), name='password_reset_complete'),
    path('journey/', views.journey_view, name='journey'),
    path('sector/', views.sector_view, name='sector'),
    path('resume/', views.resume_view, name='resume'),
    path('skills/', views.skills_view, name='skills'),
    path('results/', views.results_view, name='results'),
    path('cta/', views.cta_view, name='cta'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/resume/', views.my_resume_view, name='my_resume'),
    path('profile/delete/', views.delete_account_view, name='delete_account'),
    path('network/', views.network_view, name='network'),
    path('network/<int:user_id>/', views.member_view, name='member'),
    path('network/connect/<int:user_id>/', views.connect_view, name='connect'),
    path('results/share-link/', views.share_link_view, name='share_link'),
    path('results/<str:token>/', views.share_view, name='share'),
    path('api/jobs/', views.api_search_jobs, name='api_jobs'),
]
