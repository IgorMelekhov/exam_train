
from django.urls import path

from api.views import get_csrf, register


urlpatterns = [
    path('get_csrf/', get_csrf, name='get_csrf'),
    path('register/', register,  name='register'),
]