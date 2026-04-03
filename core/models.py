from django.db import models


class Crime(models.Model):
    case_number   = models.CharField(max_length=20, unique=True, db_index=True)
    crime_type    = models.CharField(max_length=100, db_index=True)
    description   = models.CharField(max_length=255)
    date          = models.DateTimeField(db_index=True)
    location_name = models.CharField(max_length=255, blank=True)
    arrest        = models.BooleanField(default=False)
    district      = models.CharField(max_length=10, db_index=True)
    latitude      = models.FloatField(null=True, blank=True)
    longitude     = models.FloatField(null=True, blank=True)
    year          = models.IntegerField(null=True, blank=True)
    month         = models.IntegerField(null=True, blank=True)
    hour          = models.IntegerField(null=True, blank=True)
    created_at    = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'crime'
        ordering = ['-date']

    def __str__(self):
        return f"{self.case_number} — {self.crime_type}"


class District(models.Model):
    district_id  = models.CharField(max_length=10, unique=True)
    name         = models.CharField(max_length=100)
    city         = models.CharField(max_length=100, default='Chicago')
    total_crimes = models.IntegerField(default=0)
    arrest_rate  = models.FloatField(default=0.0)

    class Meta:
        db_table = 'district'

    def __str__(self):
        return f"District {self.district_id}"


class Hotspot(models.Model):
    cluster_id  = models.IntegerField(db_index=True)
    lat         = models.FloatField()
    lng         = models.FloatField()
    density     = models.IntegerField(default=0)
    time_window = models.CharField(max_length=50)
    crime_type  = models.CharField(max_length=100, blank=True)
    risk_level  = models.CharField(max_length=20, blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'hotspot'

    def __str__(self):
        return f"Hotspot Cluster {self.cluster_id}"


class Prediction(models.Model):
    case_number    = models.CharField(max_length=20, db_index=True)
    predicted_type = models.CharField(max_length=100)
    risk_level     = models.CharField(max_length=20)
    confidence     = models.FloatField()
    district       = models.CharField(max_length=10, blank=True)
    predicted_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'prediction'

    def __str__(self):
        return f"Prediction: {self.case_number} → {self.predicted_type}"