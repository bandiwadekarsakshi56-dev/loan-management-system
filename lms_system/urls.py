from django.contrib import admin
from django.shortcuts import redirect
from django.urls import path, include
from django.http import HttpResponse
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from django.contrib.auth.views import LoginView, LogoutView

def test(request):
    return HttpResponse("CONNECTED")

urlpatterns = [
    path('admin/', admin.site.urls),
    path('test/', test),

    # 🔥 Mount loans app properly
    path('', include('loans.urls')),

    # auth
    path('accounts/', include('django.contrib.auth.urls')),

    path('login/', auth_views.LoginView.as_view(template_name='loans/login.html'), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
