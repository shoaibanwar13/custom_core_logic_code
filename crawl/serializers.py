# api/serializers.py
from rest_framework import serializers
from .models import Device, ChildBot, Proxy, Interaction, Task

class DeviceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Device
        fields = '__all__'

class ChildBotSerializer(serializers.ModelSerializer):
    device = serializers.CharField(required=False, allow_null=True)

    class Meta:
        model = ChildBot
        fields = '__all__'

    def create(self, validated_data):
        device_serial = validated_data.pop('device', None)
        if device_serial:
            device_obj, _ = Device.objects.get_or_create(serial_number=device_serial)
            validated_data['device'] = device_obj
        return super().create(validated_data)

class ProxySerializer(serializers.ModelSerializer):
    class Meta:
        model = Proxy
        fields = '__all__'

class InteractionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Interaction
        fields = '__all__'

class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = '__all__'
