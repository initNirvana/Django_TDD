from django.conf import settings
from django.db import models
from django.urls import reverse


class List(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='lists',
        blank=True,
        null=True,
        on_delete=models.CASCADE,
    )

    @property
    def name(self):
        first_item = self.item_set.first()
        return first_item.text if first_item else ''

    def get_absolute_url(self):
        return reverse('view-list', args=[self.id])


class Item(models.Model):
    text = models.TextField(default='')
    list = models.ForeignKey(List, on_delete=models.CASCADE, default=None)

    class Meta:
        ordering = ['id']
        constraints = [
            models.UniqueConstraint(
                fields=['list', 'text'],
                name='unique_item_text_per_list',
                violation_error_message='이미 리스트에 있는 아이템입니다',
            ),
        ]

    def __str__(self):
        return self.text
