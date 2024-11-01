from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi


procedures_category_summary_response = {
    200: openapi.Response(
        description="The status summary of procedures categories summary.",
        schema=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                    'summary': openapi.Schema(
                        type=openapi.TYPE_ARRAY,
                        items=openapi.Schema(
                            type=openapi.TYPE_OBJECT, properties={
                                'id': openapi.Schema(type=openapi.TYPE_INTEGER),
                                'category': openapi.Schema(type=openapi.TYPE_STRING),
                                'procedure_count': openapi.Schema(type=openapi.TYPE_INTEGER)
                            }
                        )
                    ),
                'total_procedures': openapi.Schema(type=openapi.TYPE_INTEGER),
                'total_active_procedures': openapi.Schema(type=openapi.TYPE_INTEGER),
                'total_inactive_procedures': openapi.Schema(type=openapi.TYPE_INTEGER),
            }
        ),
        examples={
            'application/json': {
                'summary': [{
                    "id": 1,
                    "category": "visualize mission-critical schemas",
                    "procedure_count": 1
                },
                    {
                    "id": 2,
                    "category": "leverage revolutionary e-business",
                    "procedure_count": 1
                }
                ],
                "total_procedures": 2,
                "total_active_procedures": 1,
                "total_inactive_procedures": 1

            }
        }
    )
}
