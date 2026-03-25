from django.db import models

class Case(models.Model):
    STATUS_CHOICES = [
        ('OPEN', 'Open'),
        ('RESOLVED', 'Resolved'),
    ]
    
    location = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='OPEN')
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField(null=True, blank=True)
    image = models.CharField(max_length=500, null=True, blank=True)
    
    class Meta:
        db_table = 'cases'
        ordering = ['-start_time']
    
    def __str__(self):
        return f"Case {self.id} - {self.location} ({self.status})"
