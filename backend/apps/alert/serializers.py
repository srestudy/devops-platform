from rest_framework import serializers
from .models import AlertChannel, AlertRule, AlertHistory


class AlertChannelSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlertChannel
        fields = '__all__'


class AlertRuleSerializer(serializers.ModelSerializer):
    channel_names = serializers.SerializerMethodField()
    
    class Meta:
        model = AlertRule
        fields = '__all__'
    
    def get_channel_names(self, obj):
        return [c.name for c in obj.channels.filter(status=True)]


class AlertHistorySerializer(serializers.ModelSerializer):
    rule_name = serializers.CharField(source='rule.name', read_only=True)
    channel_name = serializers.CharField(source='channel.name', read_only=True)
    
    class Meta:
        model = AlertHistory
        fields = '__all__'
