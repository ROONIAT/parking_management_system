from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserChangeForm, UserCreationForm
from django.utils.translation import gettext_lazy as _
from .models import User, Shift, Vehicle, ParkingLot, ParkingSpot, Tariff, ParkingRecord
from django.utils import timezone
from django.db import transaction

class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'national_id', 'first_name', 'last_name', 'role')


class CustomUserChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = User
        fields = '__all__'


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    form = CustomUserChangeForm
    add_form = CustomUserCreationForm
    model = User
    
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_staff', 'is_active')
    list_filter = ('role', 'is_staff', 'is_active', 'groups')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'national_id')
    ordering = ('username',)
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        (_('Personal info'), {'fields': ('first_name', 'last_name', 'email', 'national_id')}),
        (_('Role'), {'fields': ('role',)}), 
        (_('Permissions'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
    )
    
   
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'national_id', 'first_name', 'last_name', 'role', 'password1', 'password2'),
        }),
        (_('Permissions'), {
            'classes': ('wide',),
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups'),
        }),
    )

    def save_model(self, request, obj, form, change):
        should_cancel_shifts = False

        if change:
            old_user = User.objects.filter(pk=obj.pk).only(
                "is_active",
                "role"
            ).first()

            if old_user:
                should_cancel_shifts = (
                    old_user.is_active is True and
                    obj.is_active is False and
                    old_user.role == User.RoleChoices.OPERATOR
                )

        with transaction.atomic():
            super().save_model(request, obj, form, change)

            if should_cancel_shifts:
                obj.shifts.filter(
                    is_cancelled=False,
                    end_time__gte=timezone.now()
                ).update(
                    is_cancelled=True
                )



@admin.register(Shift)
class ShiftAdmin(admin.ModelAdmin):
    list_display = ('id', 'operator', 'start_time', 'end_time', 'display_status', 'is_cancelled')
    list_filter = ('start_time', 'is_cancelled')
    search_fields = ('operator__username', 'operator__first_name', 'operator__last_name')
    date_hierarchy = 'start_time'

    def display_status(self, obj):
        return obj.status

    display_status.short_description = 'Status'

@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ('plate_number', 'vehicle_type')
    list_filter = ('vehicle_type',)
    search_fields = ('plate_number',)


@admin.register(ParkingLot)
class ParkingLotAdmin(admin.ModelAdmin):
    list_display = ('name', 'address', 'capacity')
    search_fields = ('name', 'address')


@admin.register(ParkingSpot)
class ParkingSpotAdmin(admin.ModelAdmin):
    list_display = ('spot_number', 'parking_lot', 'allowed_type', 'is_free')
    list_filter = ('is_free', 'allowed_type', 'parking_lot')
    search_fields = ('spot_number',)


@admin.register(Tariff)
class TariffAdmin(admin.ModelAdmin):
    list_display = (
        'first_hour_rate',
        'extra_hour_rate',
        'daily_rate',
        'created_at',
        'changed_by',
        'is_active'
    )

    readonly_fields = ('created_at',)

    list_filter = ('is_active', 'created_at')

    search_fields = ('changed_by__username',)

@admin.register(ParkingRecord)
class ParkingRecordAdmin(admin.ModelAdmin):
    list_display = ('id', 'vehicle', 'parking_spot', 'operator', 'entry_time', 'exit_time', 'fee')
    list_filter = ('entry_time', 'operator')
    search_fields = ('vehicle__plate_number', 'operator__username')
    date_hierarchy = 'entry_time'
    readonly_fields = ('entry_time',)
    def display_operator(self, obj):
        if obj.operator:
            return obj.operator.username
        return "نامشخص"
