from django.shortcuts import render
from django.db.models import Count, Avg
from core.models import Crime, District, Hotspot, Prediction
from analysis.hotspot_map import generate_hotspot_map
from data_pipeline.mongo_connection import crimes_collection


def dashboard(request):
    total_crimes      = Crime.objects.count()
    total_arrests     = Crime.objects.filter(arrest=True).count()
    arrest_rate       = round((total_arrests / total_crimes * 100), 1) if total_crimes else 0
    total_hotspots    = Hotspot.objects.count()
    total_predictions = Prediction.objects.count()

    crime_types = (Crime.objects.values('crime_type')
                   .annotate(count=Count('id')).order_by('-count')[:10])
    districts   = (Crime.objects.values('district')
                   .annotate(count=Count('id')).order_by('-count')[:10])
    by_hour     = (Crime.objects.values('hour')
                   .annotate(count=Count('id')).order_by('hour'))
    by_month    = (Crime.objects.values('month')
                   .annotate(count=Count('id')).order_by('month'))
    by_year     = (Crime.objects.values('year')
                   .annotate(count=Count('id')).order_by('year'))
    risk_levels = (Prediction.objects.values('risk_level')
                   .annotate(count=Count('id')).order_by('-count'))
    arrest_by_type = (Crime.objects.values('crime_type')
                      .annotate(
                          total=Count('id'),
                          arrests=Count('id', filter=__import__('django.db.models', fromlist=['Q']).Q(arrest=True))
                      ).order_by('-total')[:8])
    top_districts_risk = (Prediction.objects.values('district', 'risk_level')
                          .annotate(count=Count('id'))
                          .order_by('district', '-count')[:30])

    col             = crimes_collection()
    mongo_total     = col.count_documents({})
    mongo_processed = col.count_documents({"processed": True})
    mongo_high_risk = col.count_documents({"risk_level": {"$in": ["HIGH", "CRITICAL"]}})

    context = {
        'total_crimes'       : total_crimes,
        'total_arrests'      : total_arrests,
        'arrest_rate'        : arrest_rate,
        'total_hotspots'     : total_hotspots,
        'total_predictions'  : total_predictions,
        'crime_types'        : list(crime_types),
        'districts'          : list(districts),
        'by_hour'            : list(by_hour),
        'by_month'           : list(by_month),
        'by_year'            : list(by_year),
        'risk_levels'        : list(risk_levels),
        'arrest_by_type'     : list(arrest_by_type),
        'top_districts_risk' : list(top_districts_risk),
        'mongo_total'        : mongo_total,
        'mongo_processed'    : mongo_processed,
        'mongo_high_risk'    : mongo_high_risk,
    }
    return render(request, 'core/dashboard.html', context)


def map_view(request):
    map_html = generate_hotspot_map()
    return render(request, 'core/map.html', {'map_html': map_html})


def prediction_view(request):
    predictions    = Prediction.objects.order_by('-predicted_at')[:500]
    risk_counts    = {
        'CRITICAL': Prediction.objects.filter(risk_level='CRITICAL').count(),
        'HIGH'    : Prediction.objects.filter(risk_level='HIGH').count(),
        'MEDIUM'  : Prediction.objects.filter(risk_level='MEDIUM').count(),
        'LOW'     : Prediction.objects.filter(risk_level='LOW').count(),
    }
    avg_confidence = Prediction.objects.aggregate(avg=Avg('confidence'))['avg'] or 0
    context = {
        'predictions'    : predictions,
        'risk_counts'    : risk_counts,
        'avg_confidence' : round(avg_confidence * 100, 1),
    }
    return render(request, 'core/prediction.html', context)