from django.db import models
from django.core.exceptions import ValidationError


class AirportNode(models.Model):
    POSITION_CHOICES = [
        ('ROOT', 'Root'),
        ('LEFT', 'Left'),
        ('RIGHT', 'Right'),
    ]

    airport_code = models.CharField(max_length=10, unique=True)
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='children'
    )
    position = models.CharField(
        max_length=10, choices=POSITION_CHOICES, default='ROOT')
    distance_from_parent = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Distance in KM from parent airport"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def clean(self):
        # ROOT validation
        if self.position == 'ROOT':
            if self.parent is not None:
                raise ValidationError("Root node cannot have a parent.")
            if self.distance_from_parent is not None:
                raise ValidationError(
                    "Root node cannot have distance from parent.")

            # Allow only one root
            qs = AirportNode.objects.filter(position='ROOT')
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if qs.exists():
                raise ValidationError("Only one root node is allowed.")

        # LEFT/RIGHT validation
        if self.position in ['LEFT', 'RIGHT']:
            if self.parent is None:
                raise ValidationError("Left/Right node must have a parent.")
            if self.distance_from_parent is None:
                raise ValidationError(
                    "Distance from parent is required for child nodes.")

            # Only one LEFT child per parent
            if self.position == 'LEFT':
                qs = AirportNode.objects.filter(
                    parent=self.parent, position='LEFT')
                if self.pk:
                    qs = qs.exclude(pk=self.pk)
                if qs.exists():
                    raise ValidationError(
                        f"{self.parent.airport_code} already has a LEFT child.")

            # Only one RIGHT child per parent
            if self.position == 'RIGHT':
                qs = AirportNode.objects.filter(
                    parent=self.parent, position='RIGHT')
                if self.pk:
                    qs = qs.exclude(pk=self.pk)
                if qs.exists():
                    raise ValidationError(
                        f"{self.parent.airport_code} already has a RIGHT child.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        if self.parent:
            return f"{self.airport_code} ({self.position} of {self.parent.airport_code}, {self.distance_from_parent} km)"
        return f"{self.airport_code} (ROOT)"
