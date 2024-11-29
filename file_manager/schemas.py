from drf_yasg import openapi

file_upload_response_schema = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    properties={
        'file': openapi.Schema(type=openapi.TYPE_FILE, description='File to be uploaded'),
        'type': openapi.Schema(type=openapi.TYPE_STRING, description='Type of the file'),
        'drawee': openapi.Schema(type=openapi.TYPE_INTEGER, description='Drawee ID (optional)', nullable=True)
    },
    required=['file', 'type'],
)
