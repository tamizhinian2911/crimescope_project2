from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Count
from core.models import Crime, Hotspot, Prediction
from api.serializers import (CrimeSerializer, HotspotSerializer,
                              PredictionSerializer)
from data_pipeline.mongo_connection import crimes_collection


@api_view(['GET'])
def crime_list(request):
    qs = Crime.objects.all()
    if request.query_params.get('type'):
        qs = qs.filter(crime_type__icontains=request.query_params['type'])
    if request.query_params.get('district'):
        qs = qs.filter(district=request.query_params['district'])
    if request.query_params.get('year'):
        qs = qs.filter(year=request.query_params['year'])
    return Response(CrimeSerializer(qs[:200], many=True).data)


@api_view(['GET'])
def crime_detail(request, pk):
    try:
        crime = Crime.objects.get(pk=pk)
    except Crime.DoesNotExist:
        return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
    return Response(CrimeSerializer(crime).data)


@api_view(['GET'])
def hotspot_list(request):
    return Response(HotspotSerializer(Hotspot.objects.all(), many=True).data)


@api_view(['GET'])
def prediction_list(request):
    return Response(PredictionSerializer(
        Prediction.objects.all()[:500], many=True).data)


@api_view(['GET'])
def stats(request):
    total_crimes  = Crime.objects.count()
    total_arrests = Crime.objects.filter(arrest=True).count()
    col = crimes_collection()
    return Response({
        'mysql': {
            'total_crimes'     : total_crimes,
            'total_arrests'    : total_arrests,
            'arrest_rate_pct'  : round(total_arrests / total_crimes * 100, 1)
                                 if total_crimes else 0,
            'total_hotspots'   : Hotspot.objects.count(),
            'crime_type_dist'  : list(
                Crime.objects.values('crime_type')
                .annotate(count=Count('id')).order_by('-count')[:10]
            ),
            'district_dist'    : list(
                Crime.objects.values('district')
                .annotate(count=Count('id')).order_by('-count')[:10]
            ),
            'risk_distribution': list(
                Prediction.objects.values('risk_level')
                .annotate(count=Count('id'))
            ),
        },
        'mongodb': {
            'total'    : col.count_documents({}),
            'processed': col.count_documents({'processed': True}),
            'high_risk': col.count_documents(
                {'risk_level': {'$in': ['HIGH', 'CRITICAL']}}
            ),
        },
    })


@api_view(['GET'])
def mongo_crime_detail(request, original_id):
    doc = crimes_collection().find_one(
        {'original_id': original_id}, {'_id': 0}
    )
    if not doc:
        return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
    return Response(doc)