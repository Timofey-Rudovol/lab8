from django.conf import settings
from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse


class Workshop(models.Model):
    name = models.CharField(max_length=120, unique=True)
    location = models.CharField(max_length=160)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'цех'
        verbose_name_plural = 'цеха'

    def __str__(self):
        return self.name


class MachineType(models.Model):
    name = models.CharField(max_length=120, unique=True)
    manufacturer = models.CharField(max_length=120)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'тип станка'
        verbose_name_plural = 'типы станков'

    def __str__(self):
        return self.name


class Machine(models.Model):
    inventory_number = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=120)
    machine_type = models.ForeignKey(MachineType, on_delete=models.PROTECT, related_name='machines')
    workshop = models.ForeignKey(Workshop, on_delete=models.PROTECT, related_name='machines')
    serial_number = models.CharField(max_length=80, unique=True)
    commissioning_date = models.DateField()
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['inventory_number']
        verbose_name = 'станок'
        verbose_name_plural = 'станки'

    def __str__(self):
        return f'{self.inventory_number} — {self.name}'


class MachinePassport(models.Model):
    machine = models.OneToOneField(Machine, on_delete=models.CASCADE, related_name='passport')
    passport_code = models.CharField(max_length=50, unique=True)
    power_rating_kw = models.DecimalField(max_digits=8, decimal_places=2)
    max_speed_rpm = models.PositiveIntegerField()
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['machine__inventory_number']
        verbose_name = 'паспорт станка'
        verbose_name_plural = 'паспорта станков'

    def __str__(self):
        return f'Паспорт {self.passport_code}'


class Profile(models.Model):
    ROLE_OPERATOR = 'operator'
    ROLE_ENGINEER = 'engineer'
    ROLE_MANAGER = 'manager'

    ROLE_CHOICES = [
        (ROLE_OPERATOR, 'Оператор'),
        (ROLE_ENGINEER, 'Инженер'),
        (ROLE_MANAGER, 'Менеджер'),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_OPERATOR)
    phone = models.CharField(max_length=30, blank=True)
    shift = models.CharField(max_length=50, blank=True)

    class Meta:
        ordering = ['user__username']
        verbose_name = 'профиль'
        verbose_name_plural = 'профили'

    def __str__(self):
        return f'{self.user.username} ({self.get_role_display()})'


class SparePart(models.Model):
    part_number = models.CharField(max_length=60, unique=True)
    name = models.CharField(max_length=120)
    unit = models.CharField(max_length=30, default='шт.')
    stock_quantity = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['name']
        verbose_name = 'запчасть'
        verbose_name_plural = 'запчасти'

    def __str__(self):
        return f'{self.part_number} — {self.name}'


class SensorReading(models.Model):
    reading_number = models.PositiveIntegerField(unique=True)
    machine = models.ForeignKey(Machine, on_delete=models.CASCADE, related_name='readings')
    captured_at = models.DateTimeField()
    vibration_frequency_hz = models.DecimalField(max_digits=7, decimal_places=2)
    power_consumption_kw = models.DecimalField(max_digits=7, decimal_places=2)
    temperature_main_c = models.DecimalField(max_digits=5, decimal_places=2)
    temperature_aux_c = models.DecimalField(max_digits=5, decimal_places=2)
    comment = models.TextField(blank=True)

    class Meta:
        ordering = ['-captured_at']
        verbose_name = 'показание'
        verbose_name_plural = 'показания'

    def __str__(self):
        return f'Показание №{self.reading_number} ({self.machine.inventory_number})'

    def get_absolute_url(self):
        return reverse('reading_detail', kwargs={'pk': self.pk})


class MaintenanceEvent(models.Model):
    EVENT_PREVENTIVE = 'preventive'
    EVENT_REPAIR = 'repair'
    EVENT_INSPECTION = 'inspection'
    EVENT_CHOICES = [
        (EVENT_PREVENTIVE, 'Плановое обслуживание'),
        (EVENT_REPAIR, 'Ремонт'),
        (EVENT_INSPECTION, 'Проверка'),
    ]

    machine = models.ForeignKey(Machine, on_delete=models.CASCADE, related_name='maintenance_events')
    performed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='maintenance_events')
    event_type = models.CharField(max_length=20, choices=EVENT_CHOICES)
    performed_at = models.DateTimeField()
    description = models.TextField()
    parts = models.ManyToManyField(SparePart, through='MaintenancePartUsage', related_name='maintenance_events')

    class Meta:
        ordering = ['-performed_at']
        verbose_name = 'событие обслуживания'
        verbose_name_plural = 'события обслуживания'

    def __str__(self):
        return f'{self.get_event_type_display()} для {self.machine.inventory_number}'


class MaintenancePartUsage(models.Model):
    maintenance_event = models.ForeignKey(MaintenanceEvent, on_delete=models.CASCADE)
    spare_part = models.ForeignKey(SparePart, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = [('maintenance_event', 'spare_part')]
        verbose_name = 'использование запчасти'
        verbose_name_plural = 'использование запчастей'

    def __str__(self):
        return f'{self.spare_part} × {self.quantity}'
