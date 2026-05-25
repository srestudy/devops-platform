from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/system/', include('apps.system.urls')),
    path('api/jenkins/', include('apps.jenkins.urls')),
    path('api/repository/', include('apps.repository.urls')),
    path('api/cicd/', include('apps.cicd.urls')),
    path('api/cmdb/', include('apps.cmdb.urls')),
    path('api/deploy/', include('apps.deploy.urls')),
    path('api/tests/', include('apps.tests.urls')),
    path('api/alert/', include('apps.alert.urls')),
    path('api/quality/', include('apps.quality.urls')),
    path('api/cost/', include('apps.cost.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
