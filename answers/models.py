from django.db import models


class Order(models.Model):
    item = models.CharField(max_length=50)


class AuditLog(models.Model):
    """Only ever written by a signal receiver, never by the caller."""

    message = models.CharField(max_length=100)
