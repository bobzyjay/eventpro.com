from django.db import models

# Create your models here.
from django.db import models
import uuid
from django.contrib.auth.models import User

class Event(models.Model):
    title = models.CharField(max_length=150)
    location = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    date = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=[('Upcoming', 'Upcoming'), ('Ongoing', 'Ongoing'), ('Past', 'Past')],
        default='Upcoming'
    )
    invite_token = models.CharField(max_length=100, unique=True, blank=True, null=True)
    organizer = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.invite_token:
            self.invite_token = str(uuid.uuid4())
        super().save(*args, **kwargs)

class Attendee(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='attendees')
    name = models.CharField(max_length=100)
    email = models.EmailField()
    status = models.CharField(
        max_length=20,
        choices=[('Accepted', 'Accepted'), ('Pending', 'Pending'), ('Declined', 'Declined')],
        default='Pending'
    )

    def __str__(self):
        return f"{self.name} ({self.email})"
    
