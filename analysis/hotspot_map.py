import folium
from folium.plugins import HeatMap, MarkerCluster
from core.models import Crime, Hotspot

RISK_COLORS = {
    'CRITICAL': '#FF0000',
    'HIGH'    : '#FF6600',
    'MEDIUM'  : '#FFAA00',
    'LOW'     : '#00AA00',
}


def generate_hotspot_map(center_lat=41.8781, center_lng=-87.6298, zoom=11):
    m = folium.Map(
        location=[center_lat, center_lng],
        zoom_start=zoom,
        tiles='CartoDB dark_matter'
    )

    # Heatmap layer
    crime_coords = list(
        Crime.objects.filter(latitude__isnull=False)
        .values_list('latitude', 'longitude')[:5000]
    )
    if crime_coords:
        HeatMap(crime_coords, min_opacity=0.3, radius=12,
                blur=10, name='Crime Heatmap').add_to(m)

    # Hotspot cluster circles
    hotspot_layer = folium.FeatureGroup(name='Hotspot Clusters')
    for h in Hotspot.objects.all():
        color = RISK_COLORS.get(h.risk_level, '#FFFFFF')
        folium.CircleMarker(
            location=[h.lat, h.lng],
            radius=max(8, min(h.density / 5, 40)),
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.5,
            popup=folium.Popup(
                f"<b>Cluster #{h.cluster_id}</b><br>"
                f"Type: {h.crime_type}<br>"
                f"Density: {h.density}<br>"
                f"Risk: <b>{h.risk_level}</b>",
                max_width=200
            ),
            tooltip=f"Cluster {h.cluster_id} — {h.risk_level}",
        ).add_to(hotspot_layer)
    hotspot_layer.add_to(m)

    # Individual crime markers
    crime_layer = MarkerCluster(name='Individual Crimes')
    for crime in Crime.objects.filter(latitude__isnull=False)[:1000]:
        folium.CircleMarker(
            location=[crime.latitude, crime.longitude],
            radius=4,
            color='#00CFFF',
            fill=True,
            fill_opacity=0.6,
            popup=folium.Popup(
                f"<b>{crime.crime_type}</b><br>"
                f"Date: {crime.date.strftime('%Y-%m-%d %H:%M')}<br>"
                f"District: {crime.district}<br>"
                f"Arrest: {'Yes' if crime.arrest else 'No'}",
                max_width=200
            ),
        ).add_to(crime_layer)
    crime_layer.add_to(m)

    folium.LayerControl(collapsed=False).add_to(m)
    return m._repr_html_()