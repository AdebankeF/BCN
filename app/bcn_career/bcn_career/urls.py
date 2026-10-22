from django.contrib import admin
from django.urls import path, include

from core.admin_login import throttled

# Wrong-password limit on /admin/login/ (must be set before admin.site.urls is read)
admin.site.login = throttled(admin.site.login)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('talent/', include('talent.urls')),
    path('', include('core.urls')),
]

# Uploaded resumes (MEDIA_ROOT) are deliberately not served over the web.
