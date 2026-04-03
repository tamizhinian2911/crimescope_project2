import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import haversine_distances
from core.models import Crime, Hotspot
from data_pipeline.mongo_connection import crimes_collection, hotspots_collection


class STDBSCAN:
    def __init__(self, eps1=0.5, eps2=24, min_samples=5):
        self.eps1        = eps1
        self.eps2        = eps2
        self.min_samples = min_samples
        self.labels_     = None

    def fit(self, coords, times):
        n          = len(coords)
        labels     = np.full(n, -1, dtype=int)
        visited    = np.zeros(n, dtype=bool)
        cluster_id = 0
        coords_rad = np.radians(coords)

        for i in range(n):
            if visited[i]:
                continue
            visited[i] = True
            neighbours = self._region_query(coords_rad, times, i)
            if len(neighbours) < self.min_samples:
                labels[i] = -1
            else:
                self._expand_cluster(coords_rad, times, labels,
                                     visited, i, neighbours, cluster_id)
                cluster_id += 1

        self.labels_ = labels
        return labels

    def _region_query(self, coords_rad, times, idx):
        ref_coord    = coords_rad[idx].reshape(1, -1)
        spatial_dist = haversine_distances(ref_coord, coords_rad)[0] * 6371.0
        time_dist    = np.abs(times - times[idx])
        return np.where(
            (spatial_dist <= self.eps1) & (time_dist <= self.eps2)
        )[0].tolist()

    def _expand_cluster(self, coords_rad, times, labels, visited,
                        idx, neighbours, cluster_id):
        labels[idx] = cluster_id
        i = 0
        while i < len(neighbours):
            pt = neighbours[i]
            if not visited[pt]:
                visited[pt] = True
                new_n = self._region_query(coords_rad, times, pt)
                if len(new_n) >= self.min_samples:
                    neighbours += [n for n in new_n if n not in neighbours]
            if labels[pt] == -1:
                labels[pt] = cluster_id
            i += 1


def _risk_from_density(density):
    if density >= 100: return 'CRITICAL'
    if density >= 50:  return 'HIGH'
    if density >= 20:  return 'MEDIUM'
    return 'LOW'


def run_stdbscan(eps1=0.5, eps2=24, min_samples=5, limit=10000):
    print("🔍 Loading data for ST-DBSCAN...")
    qs = (Crime.objects
          .filter(latitude__isnull=False, longitude__isnull=False)
          .values('id', 'case_number', 'latitude', 'longitude',
                  'date', 'crime_type', 'district')
          [:limit])
    df = pd.DataFrame(list(qs))
    if df.empty:
        print("❌ No data. Run load_crime_data first.")
        return

    df['date']       = pd.to_datetime(df['date'])
    df['time_hours'] = df['date'].astype(np.int64) / 1e9 / 3600

    coords = df[['latitude', 'longitude']].values
    times  = df['time_hours'].values

    print(f"   Running on {len(df)} points "
          f"(eps1={eps1}km, eps2={eps2}h, min={min_samples})...")

    model  = STDBSCAN(eps1=eps1, eps2=eps2, min_samples=min_samples)
    labels = model.fit(coords, times)
    df['cluster_id'] = labels

    n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
    n_noise    = (labels == -1).sum()
    print(f"   ✅ {n_clusters} clusters, {n_noise} noise points")

    # Save hotspots → MySQL
    Hotspot.objects.all().delete()
    hotspot_objs = []
    for cid in set(labels):
        if cid == -1:
            continue
        pts = df[df['cluster_id'] == cid]
        hotspot_objs.append(Hotspot(
            cluster_id  = int(cid),
            lat         = float(pts['latitude'].mean()),
            lng         = float(pts['longitude'].mean()),
            density     = len(pts),
            time_window = str(pts['date'].dt.date.mode()[0]),
            crime_type  = str(pts['crime_type'].mode()[0]),
            risk_level  = _risk_from_density(len(pts)),
        ))
    Hotspot.objects.bulk_create(hotspot_objs)
    print(f"   ✅ {len(hotspot_objs)} hotspots → MySQL")

    # Update cluster IDs → MongoDB crimes
    col = crimes_collection()
    for _, row in df.iterrows():
        col.update_one(
            {"original_id": str(row['case_number'])},
            {"$set": {"cluster_id": int(row['cluster_id']),
                      "processed": True}}
        )

    # Save hotspot summaries → MongoDB
    hcol = hotspots_collection()
    hcol.drop()
    hcol.insert_many([{
        "cluster_id" : int(h.cluster_id),
        "location"   : {"lat": h.lat, "lng": h.lng},
        "density"    : h.density,
        "time_window": h.time_window,
        "crime_type" : h.crime_type,
        "risk_level" : h.risk_level,
    } for h in hotspot_objs])

    print(f"   ✅ Hotspots → MongoDB")
    print(f"\n🎉 ST-DBSCAN complete! {n_clusters} clusters.\n")
    return df