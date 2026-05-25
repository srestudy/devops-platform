from rest_framework import serializers
from .models import BusinessLine, Product, App, Environment, Host, AppHostMapping, AppConfig, AppDependency


class BusinessLineSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessLine
        fields = '__all__'


class ProductSerializer(serializers.ModelSerializer):
    business_line_name = serializers.CharField(source='business_line.name', read_only=True)
    
    class Meta:
        model = Product
        fields = '__all__'


class EnvironmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Environment
        fields = '__all__'


class AppSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    business_line_name = serializers.CharField(source='product.business_line.name', read_only=True)
    environment_ids = serializers.ListField(child=serializers.IntegerField(), write_only=True, required=False)
    environments_detail = EnvironmentSerializer(source='environments', many=True, read_only=True)
    
    class Meta:
        model = App
        fields = ['id', 'name', 'code', 'product', 'product_name', 'business_line_name', 
                  'app_type', 'git_url', 'environment_ids', 'environments_detail',
                  'description', 'status', 'created_at', 'updated_at']
        extra_kwargs = {
            'product': {'required': True}
        }
    
    def create(self, validated_data):
        environment_ids = validated_data.pop('environment_ids', [])
        app = App.objects.create(**validated_data)
        if environment_ids:
            app.environments.set(environment_ids)
        return app
    
    def update(self, instance, validated_data):
        environment_ids = validated_data.pop('environment_ids', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if environment_ids is not None:
            instance.environments.set(environment_ids)
        return instance


class HostSerializer(serializers.ModelSerializer):
    environment_name = serializers.CharField(source='environment.name', read_only=True)
    
    class Meta:
        model = Host
        fields = '__all__'
        extra_kwargs = {
            'environment': {'required': False, 'allow_null': True}
        }


class AppConfigSerializer(serializers.ModelSerializer):
    app_name = serializers.CharField(source='app.name', read_only=True)
    env_name = serializers.CharField(source='env.name', read_only=True, allow_null=True)
    
    class Meta:
        model = AppConfig
        fields = '__all__'
        extra_kwargs = {
            'env': {'required': False, 'allow_null': True}
        }


class AppDependencySerializer(serializers.ModelSerializer):
    source_app_name = serializers.CharField(source='source_app.name', read_only=True)
    target_app_name = serializers.CharField(source='target_app.name', read_only=True)
    source_app_code = serializers.CharField(source='source_app.code', read_only=True)
    target_app_code = serializers.CharField(source='target_app.code', read_only=True)
    
    class Meta:
        model = AppDependency
        fields = '__all__'
        extra_kwargs = {
            'source_app': {'required': True},
            'target_app': {'required': True},
        }


class AppHostMappingSerializer(serializers.ModelSerializer):
    app_name = serializers.CharField(source='app.name', read_only=True)
    env_name = serializers.CharField(source='env.name', read_only=True)
    host_name = serializers.CharField(source='host.name', read_only=True)
    host_ip = serializers.CharField(source='host.ip', read_only=True)
    
    class Meta:
        model = AppHostMapping
        fields = '__all__'
