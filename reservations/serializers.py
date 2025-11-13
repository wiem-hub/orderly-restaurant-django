# reservations/serializers.py
from rest_framework import serializers
from .models import Reservation, Table

class TableSerializer(serializers.ModelSerializer):
    class Meta:
        model = Table
        fields = '__all__'

class ReservationSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')
    table = TableSerializer(read_only=True)
    table_id = serializers.IntegerField(write_only=True, required=False)

    class Meta:
        model = Reservation
        fields = '__all__'