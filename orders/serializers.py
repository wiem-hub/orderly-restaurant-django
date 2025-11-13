# orders/serializers.py
from rest_framework import serializers
from .models import Order, OrderItem, Delivery
from menu.models import MenuItem

class OrderItemSerializer(serializers.ModelSerializer):
    menu_item = serializers.PrimaryKeyRelatedField(queryset=MenuItem.objects.all())

    class Meta:
        model = OrderItem
        fields = ['menu_item', 'quantity']

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, write_only=True)
    user = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = Order
        fields = '__all__'

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        total = sum(item['menu_item'].price * item['quantity'] for item in items_data)
        order = Order.objects.create(total_price=total, user=self.context['request'].user, **validated_data)
        for item in items_data:
            OrderItem.objects.create(order=order, menu_item=item['menu_item'], quantity=item['quantity'], price=item['menu_item'].price)
        return order