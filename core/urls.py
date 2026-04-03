from django.urls import path
from core import views

urlpatterns = [
    path('',             views.dashboard,       name='dashboard'),
    path('map/',         views.map_view,         name='map'),
    path('predictions/', views.prediction_view,  name='predictions'),
]