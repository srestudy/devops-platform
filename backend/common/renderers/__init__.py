from rest_framework.renderers import JSONRenderer


class CustomJSONRenderer(JSONRenderer):
    """统一 JSON 响应格式"""
    
    def render(self, data, accepted_media_type=None, renderer_context=None):
        response = renderer_context['response'] if renderer_context else None
        
        # 如果已经是统一格式，直接返回
        if isinstance(data, dict) and 'code' in data and 'message' in data:
            return super().render(data, accepted_media_type, renderer_context)
        
        # 包装成统一格式
        wrapped_data = {
            'code': 'success',
            'message': 'ok',
            'data': data
        }
        
        return super().render(wrapped_data, accepted_media_type, renderer_context)
