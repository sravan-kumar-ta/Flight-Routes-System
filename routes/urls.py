from django.urls import path
from .views import home, path_length_view, contact

urlpatterns = [
    path('', home, name='home'),
    path('path-length/', path_length_view, name='path_length'),
    path('contact/', contact, name='contact'),
]