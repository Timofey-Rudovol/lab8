from datetime import date

from django.contrib.auth.hashers import make_password
from django.db import migrations
from django.utils import timezone


def create_demo_data(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    User = apps.get_model('auth', 'User')
    Workshop = apps.get_model('monitoring', 'Workshop')
    MachineType = apps.get_model('monitoring', 'MachineType')
    Machine = apps.get_model('monitoring', 'Machine')
    MachinePassport = apps.get_model('monitoring', 'MachinePassport')
    Profile = apps.get_model('monitoring', 'Profile')
    SparePart = apps.get_model('monitoring', 'SparePart')
    SensorReading = apps.get_model('monitoring', 'SensorReading')
    MaintenanceEvent = apps.get_model('monitoring', 'MaintenanceEvent')
    MaintenancePartUsage = apps.get_model('monitoring', 'MaintenancePartUsage')

    operator_group, _ = Group.objects.get_or_create(name='operator')
    engineer_group, _ = Group.objects.get_or_create(name='engineer')
    manager_group, _ = Group.objects.get_or_create(name='manager')

    admin_user = User.objects.create(
        username='admin',
        first_name='Админ',
        last_name='Системы',
        email='admin@example.com',
        is_staff=True,
        is_superuser=True,
        password=make_password('Admin12345'),
    )
    Profile.objects.create(user=admin_user, role='manager')
    admin_user.groups.add(manager_group)

    operator = User.objects.create(
        username='operator_demo',
        first_name='Иван',
        last_name='Оператор',
        email='operator@example.com',
        is_staff=False,
        is_superuser=False,
        password=make_password('Operator123!'),
    )
    Profile.objects.create(user=operator, role='operator', shift='Ночная смена')
    operator.groups.add(operator_group)

    engineer = User.objects.create(
        username='engineer_demo',
        first_name='Мария',
        last_name='Инженер',
        email='engineer@example.com',
        is_staff=False,
        is_superuser=False,
        password=make_password('Engineer123!'),
    )
    Profile.objects.create(user=engineer, role='engineer', shift='Дневная смена')
    engineer.groups.add(engineer_group)

    workshop = Workshop.objects.create(
        name='Механический цех №1',
        location='Корпус А, 2 этаж',
        description='Основной участок обработки металла.',
    )
    machine_type = MachineType.objects.create(
        name='Токарный станок',
        manufacturer='StankoTech',
        description='Станок для токарной обработки деталей.',
    )
    machine = Machine.objects.create(
        inventory_number='ST-1001',
        name='Токарный станок T-500',
        machine_type=machine_type,
        workshop=workshop,
        serial_number='SN-T500-001',
        commissioning_date=date(2022, 3, 15),
        is_active=True,
    )
    MachinePassport.objects.create(
        machine=machine,
        passport_code='PAS-1001',
        power_rating_kw=15.50,
        max_speed_rpm=3200,
        notes='Работает без ограничений.',
    )

    bearing = SparePart.objects.create(part_number='PRT-001', name='Подшипник', unit='шт.', stock_quantity=24)
    belt = SparePart.objects.create(part_number='PRT-002', name='Приводной ремень', unit='шт.', stock_quantity=12)

    reading = SensorReading.objects.create(
        reading_number=1,
        machine=machine,
        captured_at=timezone.now(),
        vibration_frequency_hz=12.40,
        power_consumption_kw=8.75,
        temperature_main_c=63.20,
        temperature_aux_c=58.10,
        comment='Показатели в норме.',
    )

    maintenance = MaintenanceEvent.objects.create(
        machine=machine,
        performed_by=engineer,
        event_type='preventive',
        performed_at=timezone.now(),
        description='Плановая проверка узлов и замена расходников.',
    )
    MaintenancePartUsage.objects.create(maintenance_event=maintenance, spare_part=bearing, quantity=2)
    MaintenancePartUsage.objects.create(maintenance_event=maintenance, spare_part=belt, quantity=1)


def remove_demo_data(apps, schema_editor):
    # Удаление в обратном порядке для корректного отката миграции
    MaintenancePartUsage = apps.get_model('monitoring', 'MaintenancePartUsage')
    MaintenanceEvent = apps.get_model('monitoring', 'MaintenanceEvent')
    SensorReading = apps.get_model('monitoring', 'SensorReading')
    MachinePassport = apps.get_model('monitoring', 'MachinePassport')
    Machine = apps.get_model('monitoring', 'Machine')
    SparePart = apps.get_model('monitoring', 'SparePart')
    MachineType = apps.get_model('monitoring', 'MachineType')
    Workshop = apps.get_model('monitoring', 'Workshop')
    Profile = apps.get_model('monitoring', 'Profile')
    User = apps.get_model('auth', 'User')
    Group = apps.get_model('auth', 'Group')

    MaintenancePartUsage.objects.all().delete()
    MaintenanceEvent.objects.all().delete()
    SensorReading.objects.all().delete()
    MachinePassport.objects.all().delete()
    Machine.objects.all().delete()
    SparePart.objects.all().delete()
    MachineType.objects.all().delete()
    Workshop.objects.all().delete()
    Profile.objects.all().delete()
    User.objects.filter(username__in=['admin', 'operator_demo', 'engineer_demo']).delete()
    Group.objects.filter(name__in=['operator', 'engineer', 'manager']).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('monitoring', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_demo_data, remove_demo_data),
    ]
