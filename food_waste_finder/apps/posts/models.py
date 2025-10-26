from django.db import models

class PostModel(models.Model):
    food_name = models.CharField(max_length=100)
    location = models.CharField(max_length=100)
    expiration_time = models.DurationField()
    report_time = models.DateTimeField()
    amount = models.IntegerField()
    present = models.BooleanField()

    def __str__(self):
        return self.food_name