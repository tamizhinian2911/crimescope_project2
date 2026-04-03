from django.contrib import admin
from core.models import Crime, District, Hotspot, Prediction


@admin.register(Crime)
class CrimeAdmin(admin.ModelAdmin):
    list_display  = ('case_number', 'crime_type', 'date', 'district', 'arrest', 'latitude', 'longitude')
    list_filter   = ('crime_type', 'arrest', 'district', 'year')
    search_fields = ('case_number', 'crime_type', 'description', 'location_name')
    ordering      = ('-date',)
    list_per_page = 50


@admin.register(District)
class DistrictAdmin(admin.ModelAdmin):
    list_display  = ('district_id', 'name', 'city', 'total_crimes', 'arrest_rate')
    ordering      = ('-total_crimes',)


@admin.register(Hotspot)
class HotspotAdmin(admin.ModelAdmin):
    list_display  = ('cluster_id', 'crime_type', 'risk_level', 'density', 'lat', 'lng', 'time_window')
    list_filter   = ('risk_level', 'crime_type')
    ordering      = ('-density',)


@admin.register(Prediction)
class PredictionAdmin(admin.ModelAdmin):
    list_display  = ('case_number', 'predicted_type', 'risk_level', 'confidence', 'district', 'predicted_at')
    list_filter   = ('risk_level', 'predicted_type')
    search_fields = ('case_number',)
    ordering      = ('-predicted_at',)
    list_per_page = 50