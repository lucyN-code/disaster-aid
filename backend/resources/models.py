from django.conf import settings
from django.db import models

class Resource(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField()
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    def __str__(self):
        return self.name
