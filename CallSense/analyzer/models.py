from django.db import models

# Create your models here.
# analyzer/models.py

class AudioFile(models.Model):
    file = models.CharField(max_length=500)
    uploaded_at = models.DateTimeField(auto_now_add=True)

