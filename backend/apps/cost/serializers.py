from rest_framework import serializers
from .models import CloudAccount, CloudResource, CostBill, Budget


class CloudAccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = CloudAccount
        fields = '__all__'
        extra_kwargs = {
            'secret_key': {'write_only': True},
            'access_key': {'write_only': True},
        }


class CloudAccountListSerializer(serializers.ModelSerializer):
    class Meta:
        model = CloudAccount
        fields = ['id', 'name', 'provider', 'account_id', 'region', 'status', 'created_at']


class CloudResourceSerializer(serializers.ModelSerializer):
    account_name = serializers.CharField(source='account.name', read_only=True)
    app_name = serializers.CharField(source='app.name', read_only=True)
    env_name = serializers.CharField(source='env.name', read_only=True)
    
    class Meta:
        model = CloudResource
        fields = '__all__'


class CostBillSerializer(serializers.ModelSerializer):
    account_name = serializers.CharField(source='account.name', read_only=True)
    resource_name = serializers.CharField(source='resource.resource_name', read_only=True)
    
    class Meta:
        model = CostBill
        fields = '__all__'


class BudgetSerializer(serializers.ModelSerializer):
    channel_names = serializers.SerializerMethodField()
    app_names = serializers.SerializerMethodField()
    env_names = serializers.SerializerMethodField()
    account_names = serializers.SerializerMethodField()
    
    class Meta:
        model = Budget
        fields = '__all__'
    
    def get_channel_names(self, obj):
        return [c.name for c in obj.alert_channels.filter(status=True)]
    
    def get_app_names(self, obj):
        return [a.name for a in obj.apps.filter(status=True)]
    
    def get_env_names(self, obj):
        return [e.name for e in obj.envs.filter(status=True)]
    
    def get_account_names(self, obj):
        return [a.name for a in obj.accounts.filter(status=True)]


class CostOverviewSerializer(serializers.Serializer):
    total_monthly = serializers.DecimalField(max_digits=12, decimal_places=2)
    total_resources = serializers.IntegerField()
    total_accounts = serializers.IntegerField()
    trend = serializers.ListField()
    top_resources = serializers.ListField()
    by_app = serializers.ListField()
