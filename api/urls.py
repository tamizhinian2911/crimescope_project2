from django.urls import path
from api import views

urlpatterns = [
    path('crimes/',                         views.crime_list,         name='api-crimes'),
    path('crimes/<int:pk>/',                views.crime_detail,       name='api-crime-detail'),
    path('hotspots/',                       views.hotspot_list,       name='api-hotspots'),
    path('predictions/',                    views.prediction_list,    name='api-predictions'),
    path('stats/',                          views.stats,              name='api-stats'),
    path('mongo/crimes/<str:original_id>/', views.mongo_crime_detail, name='api-mongo-crime'),
]