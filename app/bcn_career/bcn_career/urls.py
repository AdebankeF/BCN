from django.contrib import admin
from django.urls import path, include

from core.admin_login import require_2fa, throttled

# The 6-digit code and the wrong-password limit on /admin/login/ (set before admin.site.urls is read)
require_2fa(admin.site)
admin.site.login = throttled(admin.site.login)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('talent/', include('talent.urls')),
    path('careers/hiring-across-canada/', include('directory.urls')),
    path('', include('core.urls')),
]

# Uploaded resumes (MEDIA_ROOT) are deliberately not served over the web.
