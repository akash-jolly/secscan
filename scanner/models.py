from django.db import models
# from django.contrib.postgres.fields import ArrayField  # Only if using Postgres


from django.db import models

# -------------------------
# Minimal Scan model (v1)
# -------------------------
class Scan(models.Model):
    url = models.URLField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True)
    reachable = models.BooleanField(default=False)
    status_code = models.IntegerField(null=True, blank=True)
    is_https = models.BooleanField(default=False)

    has_csp = models.BooleanField(default=False)
    has_hsts = models.BooleanField(default=False)
    has_xfo = models.BooleanField(default=False)
    has_xcto = models.BooleanField(default=False)

    admin_path_found = models.BooleanField(default=False)
    login_path_found = models.BooleanField(default=False)

    risk_score = models.IntegerField(default=0)
    summary = models.TextField(blank=True)

    def __str__(self):
        return f"{self.url} @ {self.created_at}"


class Endpoint(models.Model):
    scan = models.ForeignKey("Scan", on_delete=models.CASCADE, related_name="endpoints")
    url = models.URLField(max_length=2000)
    parent = models.URLField(max_length=2000, blank=True)
    depth = models.IntegerField(default=0)
    status_code = models.IntegerField(null=True, blank=True)
    has_html = models.BooleanField(default=False)
    internal_links_count = models.IntegerField(default=0)
    forms_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.url


class FormEntry(models.Model):
    endpoint = models.ForeignKey(Endpoint, on_delete=models.CASCADE, related_name="forms")
    action = models.URLField(max_length=2000)
    method = models.CharField(max_length=10)
    input_names = models.TextField()  # store as CSV or JSON manually
    has_csrf = models.BooleanField(default=False)

    def __str__(self):
        return f"Form @ {self.endpoint.url}"
