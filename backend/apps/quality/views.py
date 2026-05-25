import requests
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from common.exceptions import CustomAPIException
from .models import SonarProject, QualityReport
from .serializers import SonarProjectSerializer, QualityReportSerializer


class SonarProjectViewSet(viewsets.ModelViewSet):
    queryset = SonarProject.objects.filter(is_deleted=False)
    serializer_class = SonarProjectSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['app', 'status']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        keyword = self.request.query_params.get('keyword')
        if keyword:
            queryset = queryset.filter(name__icontains=keyword)
        return queryset
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_deleted = True
        instance.save()
        return Response({'code': 'success', 'message': '删除成功', 'data': None})
    
    @action(detail=True, methods=['post'])
    def sync(self, request, pk=None):
        """同步 SonarQube 质量数据"""
        instance = self.get_object()
        
        try:
            headers = {'Authorization': f'Bearer {instance.sonar_token}'}
            
            # 获取项目指标
            metrics_url = f"{instance.sonar_url.rstrip('/')}/api/measures/component"
            params = {
                'component': instance.key,
                'metricKeys': 'bugs,vulnerabilities,code_smells,coverage,duplicated_lines_density,ncloc'
            }
            resp = requests.get(metrics_url, headers=headers, params=params, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            
            measures = {m['metric']: m['value'] for m in data.get('component', {}).get('measures', [])}
            
            report = QualityReport.objects.create(
                project=instance,
                version=request.data.get('version', 'latest'),
                bugs=int(measures.get('bugs', 0)),
                vulnerabilities=int(measures.get('vulnerabilities', 0)),
                code_smells=int(measures.get('code_smells', 0)),
                coverage=float(measures.get('coverage', 0)),
                duplicated_lines_density=float(measures.get('duplicated_lines_density', 0)),
                lines_of_code=int(measures.get('ncloc', 0)),
                report_url=f"{instance.sonar_url.rstrip('/')}/dashboard?id={instance.key}",
                raw_data=measures
            )
            
            return Response({
                'code': 'success',
                'message': '同步成功',
                'data': QualityReportSerializer(report).data
            })
            
        except Exception as e:
            raise CustomAPIException(f'同步失败: {e}')


class QualityReportViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = QualityReport.objects.all()
    serializer_class = QualityReportSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['project']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        keyword = self.request.query_params.get('keyword')
        if keyword:
            queryset = queryset.filter(project__name__icontains=keyword)
        return queryset
