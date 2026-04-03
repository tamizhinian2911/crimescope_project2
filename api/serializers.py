from rest_framework import serializers
from core.models import Crime, District, Hotspot, Prediction


class CrimeSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Crime
        fields = '__all__'


class DistrictSerializer(serializers.ModelSerializer):
    class Meta:
        model  = District
        fields = '__all__'


class HotspotSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Hotspot
        fields = '__all__'


class PredictionSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Prediction
        fields = '__all__'