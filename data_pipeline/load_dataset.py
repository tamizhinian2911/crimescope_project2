from data_pipeline.preprocess import load_and_clean, tag_crime
from data_pipeline.mongo_connection import crimes_collection
from core.models import Crime, District


def load_dataset(csv_path: str, max_rows: int = 50000):
    df = load_and_clean(csv_path, max_rows=max_rows)

    # ── MySQL ──────────────────────────────────────────────────────────────────
    print("\n💾 Inserting into MySQL...")
    existing = set(Crime.objects.values_list('case_number', flat=True))
    mysql_objects = []
    for _, row in df.iterrows():
        case_num = str(row['Case Number'])
        if case_num in existing:
            continue
        mysql_objects.append(Crime(
            case_number   = case_num,
            crime_type    = str(row['Primary Type']),
            description   = str(row['Description'])[:255],
            date          = row['Date'],
            location_name = str(row['Location Description'])[:255],
            arrest        = row['Arrest'],
            district      = str(row['District']),
            latitude      = float(row['Latitude']),
            longitude     = float(row['Longitude']),
            year          = int(row['year']),
            month         = int(row['month']),
            hour          = int(row['hour']),
        ))
    Crime.objects.bulk_create(mysql_objects, batch_size=1000, ignore_conflicts=True)
    print(f"   ✅ {len(mysql_objects)} records → MySQL")

    # ── District summary ───────────────────────────────────────────────────────
    for district_id, grp in df.groupby('District'):
        District.objects.update_or_create(
            district_id=str(district_id),
            defaults={
                'name'        : f"District {district_id}",
                'total_crimes': len(grp),
                'arrest_rate' : round(grp['Arrest'].mean() * 100, 2),
            }
        )

    # ── MongoDB ────────────────────────────────────────────────────────────────
    print("\n🍃 Inserting into MongoDB...")
    col = crimes_collection()
    col.drop()

    mongo_docs = []
    for _, row in df.iterrows():
        mongo_docs.append({
            "original_id"     : str(row['Case Number']),
            "raw_description" : str(row['Description']),
            "date"            : row['Date'].isoformat(),
            "year"            : int(row['year']),
            "month"           : int(row['month']),
            "hour"            : int(row['hour']),
            "location"        : {
                "lat": float(row['Latitude']),
                "lng": float(row['Longitude'])
            },
            "district"        : str(row['District']),
            "crime_type"      : str(row['Primary Type']),
            "location_name"   : str(row['Location Description']),
            "arrest"          : bool(row['Arrest']),
            "tags"            : tag_crime(row),
            "cluster_id"      : None,
            "risk_level"      : None,
            "source"          : "chicago_crime_csv",
            "processed"       : False,
        })

    if mongo_docs:
        col.insert_many(mongo_docs, ordered=False)

    col.create_index("original_id", unique=True)
    col.create_index("district")
    col.create_index("crime_type")
    col.create_index([("location.lat", 1), ("location.lng", 1)])

    print(f"   ✅ {len(mongo_docs)} documents → MongoDB")
    print(f"\n🎉 Load complete! {len(df)} records in both databases.\n")