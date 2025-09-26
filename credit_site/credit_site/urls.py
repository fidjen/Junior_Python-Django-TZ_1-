from django.urls import path
from django.contrib import admin
from core.views import ClientsAPIView
from rest_framework.authtoken.views import obtain_auth_token


urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/token', obtain_auth_token, name='api_auth_token'),
    path('api/clients/report/', ClientsAPIView.as_view()),
]
