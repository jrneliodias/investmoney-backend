from drf_yasg.inspectors import PaginatorInspector
from drf_yasg import openapi


class LimitOffsetPaginatorInspectorClass(PaginatorInspector):
    def get_paginated_response(self, paginator, response_schema):
        return openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'content': response_schema,
                'page': openapi.Schema(type=openapi.TYPE_INTEGER),
                'size': openapi.Schema(type=openapi.TYPE_INTEGER, format=openapi.FORMAT_URI, x_nullable=True),
                'total_elements': openapi.Schema(type=openapi.TYPE_INTEGER,  format=openapi.FORMAT_URI, x_nullable=True),
                'total_pages': openapi.Schema(type=openapi.TYPE_INTEGER),
            },
            required=['results']
        )
