from rest_framework import serializers
from .models import SonarProject, QualityReport


class SonarProjectSerializer(serializers.ModelSerializer):
    app_name = serializers.CharField(source='app.name', read_only=True)
    
    class Meta:
        model = SonarProject
        fields = '__all__'
        extra_kwargs = {
            'sonar_token': {'write_only': True},
        }


class QualityReportSerializer(serializers.ModelSerializer):
    project_name = serializers.CharField(source='project.name', read_only=True)
    
    class Meta:
        model = QualityReport
        fields = '__all__'
