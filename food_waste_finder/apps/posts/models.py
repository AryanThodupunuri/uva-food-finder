from django.db import models
from django.conf import settings

class PostModel(models.Model):
    food_name = models.CharField(max_length=100)
    location = models.CharField(max_length=100)
    expiration_time = models.DurationField()
    amount = models.IntegerField()
    present = models.BooleanField()
    # Optional picture for the post; stored in MEDIA (S3 when USE_S3=1)
    image = models.ImageField(upload_to="post_images/", blank=True, null=True)

    def __str__(self):
        return self.food_name


class Message(models.Model):
    """Chat message model for post-specific conversations."""
    post = models.ForeignKey(PostModel, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sent_messages")
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.sender.email} - {self.post.food_name} - {self.created_at}"
