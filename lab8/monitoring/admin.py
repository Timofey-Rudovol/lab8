from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User

from .models import (
    Machine,
    MachinePassport,
    MachineType,
    MaintenanceEvent,
    MaintenancePartUsage,
    Profile,
    SensorReading,
    SparePart,
    Workshop,
)


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    extra = 0


class CustomUserAdmin(BaseUserAdmin):
    inlines = [ProfileInline]


if admin.site.is_registered(User):
    admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)


@admin.register(Workshop)
class WorkshopAdmin(admin.ModelAdmin):
    list_display = ('name', 'location')
    search_fields = ('name', 'location')


@admin.register(MachineType)
class MachineTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'manufacturer')
    search_fields = ('name', 'manufacturer')


class SensorReadingInline(admin.TabularInline):
    model = SensorReading
    extra = 0
    fields = ('reading_number', 'captured_at', 'vibration_frequency_hz', 'power_consumption_kw', 'temperature_main_c', 'temperature_aux_c')
    readonly_fields = ()


class MachinePassportInline(admin.StackedInline):
    model = MachinePassport
    extra = 0


class MaintenanceEventInline(admin.TabularInline):
    model = MaintenanceEvent
    extra = 0
    fields = ('event_type', 'performed_by', 'performed_at')


@admin.register(Machine)
class MachineAdmin(admin.ModelAdmin):
    list_display = ('inventory_number', 'name', 'machine_type', 'workshop', 'is_active')
    list_filter = ('machine_type', 'workshop', 'is_active')
    search_fields = ('inventory_number', 'name', 'serial_number')
    inlines = [MachinePassportInline, SensorReadingInline, MaintenanceEventInline]


@admin.register(MachinePassport)
class MachinePassportAdmin(admin.ModelAdmin):
    list_display = ('passport_code', 'machine', 'power_rating_kw', 'max_speed_rpm')
    search_fields = ('passport_code', 'machine__inventory_number')


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'phone', 'shift')
    list_filter = ('role',)
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'phone')


@admin.register(SparePart)
class SparePartAdmin(admin.ModelAdmin):
    list_display = ('part_number', 'name', 'unit', 'stock_quantity')
    search_fields = ('part_number', 'name')


class MaintenancePartUsageInline(admin.TabularInline):
    model = MaintenancePartUsage
    extra = 1


@admin.register(MaintenanceEvent)
class MaintenanceEventAdmin(admin.ModelAdmin):
    list_display = ('machine', 'event_type', 'performed_by', 'performed_at')
    list_filter = ('event_type', 'performed_by')
    search_fields = ('machine__inventory_number', 'description')
    inlines = [MaintenancePartUsageInline]


@admin.register(SensorReading)
class SensorReadingAdmin(admin.ModelAdmin):
    list_display = ('reading_number', 'machine', 'captured_at', 'vibration_frequency_hz', 'power_consumption_kw')
    list_filter = ('machine',)
    search_fields = ('reading_number', 'machine__inventory_number')
    date_hierarchy = 'captured_at'
