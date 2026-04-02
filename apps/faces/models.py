from django.db import models


class FaceProfile(models.Model):
    name = models.CharField(max_length=255)
    notes = models.TextField(blank=True)
    photo = models.ImageField(upload_to='faces/profiles/')
    is_watchlisted = models.BooleanField(default=False)
    watchlist_reason = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class FaceEmbedding(models.Model):
    profile = models.ForeignKey(FaceProfile, on_delete=models.CASCADE, related_name='embeddings')
    embedding = models.BinaryField()
    source_photo = models.ImageField(upload_to='faces/embeddings/')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Embedding for {self.profile.name}"
