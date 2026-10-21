from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('talent/', include('talent.urls')),
    path('', include('core.urls')),
]

# Uploaded resumes (MEDIA_ROOT) are deliberately not served over the web.
