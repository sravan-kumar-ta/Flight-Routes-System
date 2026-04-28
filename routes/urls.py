from django.urls import path
from .views import home, path_length_view, shortest_route_view, longest_route_view

urlpatterns = [
    path('', home, name='home'),
    path('path-length/', path_length_view, name='path_length'),
    path('shortest-route/', shortest_route_view, name='shortest_route'),
    path('longest-route/', longest_route_view, name='longest_route'),
]