from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.generic import TemplateView
from django.views.static import serve


urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
    path('favicon.ico', serve, {'path': 'favicon.ico', 'document_root': settings.FRONTEND_BUILD_DIR}),
    path('manifest.json', serve, {'path': 'manifest.json', 'document_root': settings.FRONTEND_BUILD_DIR}),
    path('logo192.png', serve, {'path': 'logo192.png', 'document_root': settings.FRONTEND_BUILD_DIR}),
    path('logo512.png', serve, {'path': 'logo512.png', 'document_root': settings.FRONTEND_BUILD_DIR}),
    path('robots.txt', serve, {'path': 'robots.txt', 'document_root': settings.FRONTEND_BUILD_DIR}),
    re_path(r'^static/(?P<path>.*)$', serve, {'document_root': settings.FRONTEND_BUILD_DIR / 'static'}),
    re_path(r'^(?!api/|admin/|media/).*$', TemplateView.as_view(template_name='index.html')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
