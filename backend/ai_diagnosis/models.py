from django.db import models
from django.conf import settings


class PlantDiagnosis(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='diagnoses')
    crop_type = models.CharField(max_length=50, default='Maïs')
    image = models.ImageField(upload_to='diagnoses/', null=True, blank=True)
    detected_disease = models.CharField(max_length=150)
    scientific_name = models.CharField(max_length=150, blank=True, default='')
    confidence_score = models.FloatField(default=0.92)  # Ex: 0.95 = 95%
    affected_area_pct = models.FloatField(default=15.0)  # Ex: 15.0 = 15%
    severity_level = models.CharField(max_length=20, default='MODÉRÉ')  # FAIBLE, MODÉRÉ, SÉVÈRE
    symptoms = models.TextField()
    treatment_recommendation = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.crop_type} - {self.detected_disease} ({self.created_at.strftime('%Y-%m-%d')})"


class ChatMessage(models.Model):
    class Sender(models.TextChoices):
        USER = 'user', 'Agriculteur'
        ASSISTANT = 'assistant', 'Hakili AI'

    class Language(models.TextChoices):
        FRENCH = 'fr', 'Français'
        BAMBARA = 'bm', 'Bambara (Bamanankan)'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='chat_messages')
    sender = models.CharField(max_length=15, choices=Sender.choices, default=Sender.USER)
    message = models.TextField()
    language = models.CharField(max_length=10, choices=Language.choices, default=Language.FRENCH)
    context_used = models.JSONField(null=True, blank=True, help_text="Données terrain injectées (sol, météo, alertes)")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"[{self.get_sender_display()}] {self.user.phone_number}: {self.message[:30]}..."
