from django.db import models

class VoiceToText(models.Model):
    tipo = models.CharField(max_length=100)
    archivo = models.FileField(upload_to='audio/')
    transcripcion = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.tipo