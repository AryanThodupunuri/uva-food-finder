"""
URL configuration for mysite project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.static import serve
# from apps.hello.views import home
from django.views.generic import TemplateView
from django.contrib.auth.views import LogoutView

urlpatterns = [
    path('admin/', admin.site.urls),
    # path("", home),
    path('', TemplateView.as_view(template_name='index.html')),
    path('accounts/', include('allauth.urls')), # all OAuth operations will be performed under this route
    path('accounts/', include('apps.accounts.urls', namespace='accounts')),
    path('posts/', include('apps.posts.urls', namespace='posts')),
    path('logout', LogoutView.as_view()) # default Django logout view at /logout
]

# AI Citation
# Description: Fixed media file serving to work when DEBUG=False by using serve view directly instead of static() helper.
# AI Use: Generated with Cursor/Auto on December 08, 2024
#   Prompt: "Okay, there seems to be a problem with images. Wherever an image is supposed to load, there's just a little icon indicating an image should be present but I can't see the actual thing."
# Notes: Use django.views.static.serve directly to serve media files in local development when not using S3, as static() helper doesn't work when DEBUG=False.

# Serve media files in local development (when not using S3 and not on Heroku)
if not settings.USE_S3 and not getattr(settings, 'IS_HEROKU_APP', False):
    urlpatterns += [
        path(f'{settings.MEDIA_URL.strip("/")}/<path:path>', serve, {'document_root': str(settings.MEDIA_ROOT)}),
    ]
