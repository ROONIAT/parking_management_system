from django.db import models, transaction
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from django.core.exceptions import ValidationError



class User(AbstractUser):
    class RoleChoices(models.TextChoices):
        ADMIN = 'Admin', 'Admin'
        OPERATOR = 'Operator', 'Operator'
        MANAGER = 'Manager', 'Manager'
        OWNER = 'Owner', 'Owner'

    national_id = models.CharField(max_length=10, unique=True, null=True, blank=True)
    role = models.CharField(max_length=10,
                             choices=RoleChoices.choices,
                               default=RoleChoices.OPERATOR)
    

    def save(self, *args, **kwargs):
        was_deactivated = False

        if self.pk:
            old_user = User.objects.filter(pk=self.pk).only("is_active", "role").first()

            if old_user:
                was_deactivated = (
                    old_user.is_active is True and
                    self.is_active is False and
                    old_user.role == self.RoleChoices.OPERATOR
                )

        with transaction.atomic():
            super().save(*args, **kwargs)

            if was_deactivated:
                now = timezone.now()

                self.shifts.filter(
                    is_cancelled=False,
                    end_time__gte=now
                ).update(
                    is_cancelled=True
                )
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.role})"


class Shift(models.Model):
    class StatusChoices(models.TextChoices):
        SCHEDULED = 'Scheduled', 'Scheduled'
        ACTIVE = 'Active', 'Active'
        FINISHED = 'Finished', 'Finished'

    operator = models.ForeignKey(User,
                                 on_delete=models.CASCADE, 
                                 limit_choices_to={'role': 'Operator'}, 
                                 related_name='shifts')
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    is_cancelled = models.BooleanField(default=False)

    def get_status(self):
        if self.is_cancelled:
            return "Cancelled"

        now = timezone.localtime(timezone.now())
        start = timezone.localtime(self.start_time)
        end = timezone.localtime(self.end_time)

        if now < start:
            return self.StatusChoices.SCHEDULED

        if start <= now <= end:
            return self.StatusChoices.ACTIVE

        return self.StatusChoices.FINISHED

    @property
    def status(self):
        return self.get_status()

    def clean(self):
        if self.end_time <= self.start_time:
            raise ValidationError('زمان پایان شیفت باید بعد از زمان شروع باشد.')

        overlapping_shift = Shift.objects.filter(
        is_cancelled=False,
        start_time__lt=self.end_time,
        end_time__gt=self.start_time,
    )

        if self.pk:
            overlapping_shift = overlapping_shift.exclude(pk=self.pk)

        if overlapping_shift.exists():
            raise ValidationError('در این بازه زمانی شیفت دیگری (برای این اپراتور یا اپراتور دیگر) رزرو شده است.')
        
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Shift {self.id} - {self.operator.username}"


class Vehicle(models.Model):
    class TypeChoices(models.TextChoices):
        CAR = 'Car', 'Car'
        MOTORCYCLE = 'Motorcycle', 'Motorcycle'

    plate_number = models.CharField(max_length=20, unique=True)
    vehicle_type = models.CharField(max_length=15, choices=TypeChoices.choices)
    model_name = models.CharField(max_length=50, null=True, blank=True) # اضافه شد
    color = models.CharField(max_length=30, null=True, blank=True)

    driver_phone = models.CharField(max_length=11, null=True, blank=True, verbose_name="شماره راننده")

    def __str__(self):
        return self.plate_number


class ParkingLot(models.Model):
    name = models.CharField(max_length=100)
    address = models.TextField()
    capacity = models.PositiveIntegerField()

    def __str__(self):
        return self.name


class ParkingSpot(models.Model):
    class AllowedTypeChoices(models.TextChoices):
        CAR = 'Car', 'Car'
        MOTORCYCLE = 'Motorcycle', 'Motorcycle'

    spot_number = models.CharField(max_length=10, unique=True)
    is_free = models.BooleanField(default=True)
    allowed_type = models.CharField(max_length=15, choices=AllowedTypeChoices.choices)
    parking_lot = models.ForeignKey(ParkingLot, on_delete=models.CASCADE, related_name='spots', null=True, blank=True)

    def __str__(self):
        return f"Spot {self.spot_number} ({'Free' if self.is_free else 'Occupied'})"


class Tariff(models.Model):
    first_hour_rate = models.DecimalField(max_digits=10, decimal_places=0)
    extra_hour_rate = models.DecimalField(max_digits=10, decimal_places=0)
    daily_rate = models.DecimalField(max_digits=10, decimal_places=0)

    created_at = models.DateTimeField(auto_now_add=True)

    changed_by = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'Manager'}, related_name='tariffs', null=True, blank=True)

    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Tariff {self.created_at.date()} - Active: {self.is_active}"


class ParkingRecord(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='records')
    parking_spot = models.ForeignKey(ParkingSpot, on_delete=models.SET_NULL, null=True, related_name='records')
    operator = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='processed_records') # اپراتوری که ثبت کرده
    
    entry_time = models.DateTimeField(default=timezone.now)
    exit_time = models.DateTimeField(null=True, blank=True)
    total_duration = models.FloatField(null=True, blank=True, help_text="Duration in hours")
    fee = models.FloatField(null=True, blank=True)

    def __str__(self):
        return f"Record {self.id} - {self.vehicle.plate_number}"