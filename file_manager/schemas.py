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

drawee_files_download_response_schema = {
    "operation_description": "Get all files related to a specific Drawee and their presigned download URLs.",
    "responses": {
        200: openapi.Response(
            description="List of files with download URLs",
            schema=openapi.Schema(
                type=openapi.TYPE_ARRAY,
                items=openapi.Schema(
                        type=openapi.TYPE_OBJECT,
                        properties={
                            'id': openapi.Schema(type=openapi.TYPE_INTEGER, description='ID of the file'),
                            'file_name': openapi.Schema(type=openapi.TYPE_STRING, description='Name of the file'),
                            'file_url': openapi.Schema(type=openapi.TYPE_STRING, description='Original URL of the file on S3'),
                            'uploaded_at': openapi.Schema(type=openapi.FORMAT_DATETIME, description='Timestamp when the file was uploaded'),
                            'type': openapi.Schema(type=openapi.TYPE_STRING, description='Type of the file'),
                            'status': openapi.Schema(type=openapi.TYPE_STRING, description='Status of the file'),
                            'drawee': openapi.Schema(type=openapi.TYPE_INTEGER, description='ID of the drawee associated with the file'),
                            'download_url': openapi.Schema(type=openapi.TYPE_STRING, description='Presigned download URL for the file'),
                        }
                ),
                example=[
                    {
                        "id": 1,
                        "file_name": "somefile.jpg",
                        "file_url": "https://example-bucket.s3.amazonaws.com/somefile.jpg",
                        "uploaded_at": "2024-11-28T12:34:56Z",
                        "type": "document",
                        "status": "active",
                        "drawee": 3,
                        "download_url": "https://example-bucket.s3.amazonaws.com/somefile.jpg?AWSAccessKeyId=AKIA...&Expires=1609459200&Signature=..."
                    },
                    {
                        "id": 2,
                        "file_name": "anotherfile.pdf",
                        "file_url": "https://example-bucket.s3.amazonaws.com/anotherfile.pdf",
                        "uploaded_at": "2024-11-28T14:34:56Z",
                        "type": "contract",
                        "status": "active",
                        "drawee": 3,
                        "download_url": "https://example-bucket.s3.amazonaws.com/anotherfile.pdf?AWSAccessKeyId=AKIA...&Expires=1609459200&Signature=..."
                    }
                ]
            ),

        ),
        400: "Bad Request",
        404: "Drawee not found",
        500: "Internal Server Error"
    }
}
