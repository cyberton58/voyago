import uuid
from django.db import models

class QuizRun(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    first_name = models.CharField(max_length=60)
    last_name = models.CharField(max_length=60)
    variant = models.PositiveSmallIntegerField()
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    score = models.PositiveSmallIntegerField(default=0)
    elapsed_seconds = models.PositiveIntegerField(default=0)
    completed = models.BooleanField(default=False)

    class Meta:
        ordering = ["-score", "elapsed_seconds", "completed_at"]

class SavedAttempt(models.Model):
    run = models.OneToOneField(QuizRun, on_delete=models.CASCADE, related_name="attempt")
    answers = models.JSONField(default=dict)
