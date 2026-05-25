from rest_framework.views import exception_handler
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework import status


class CustomAPIException(APIException):
    """自定义业务异常"""
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = '业务错误'
    default_code = 'business_error'

    def __init__(self, detail=None, code=None, status_code=None):
        if status_code is not None:
            self.status_code = status_code
        super().__init__(detail, code)


def custom_exception_handler(exc, context):
    """统一异常处理"""
    response = exception_handler(exc, context)
    
    if response is not None:
        if isinstance(exc, APIException):
            detail = response.data
            if isinstance(detail, dict):
                errors = []
                for field, msgs in detail.items():
                    if isinstance(msgs, list):
                        errors.append(f"{field}: {msgs[0]}")
                    else:
                        errors.append(f"{field}: {msgs}")
                message = '; '.join(errors) if errors else '请求参数错误'
            else:
                message = str(detail)
            
            response.data = {
                'code': getattr(exc, 'default_code', 'error'),
                'message': message,
                'data': None
            }
    else:
        import logging
        logger = logging.getLogger('django')
        logger.exception('Unhandled exception')
        
        response = Response(
            {
                'code': 'internal_error',
                'message': '服务器内部错误',
                'data': None
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    
    return response
