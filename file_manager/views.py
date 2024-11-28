from django.shortcuts import render
import boto3
from django.conf import settings
from rest_framework import generics, status
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from .models import S3File
from .serializers import S3FileSerializer
from rest_framework.views import APIView


class FileUploadView(generics.CreateAPIView):
    parser_classes = (MultiPartParser, FormParser)
    queryset = S3File.objects.all()
    serializer_class = S3FileSerializer

    def perform_create(self, serializer):
        file = self.request.FILES['file']
        s3 = boto3.client(
            's3',
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_S3_REGION_NAME
        )
        bucket_name = settings.AWS_STORAGE_BUCKET_NAME
        s3.upload_fileobj(file, bucket_name, file.name)
        file_url = f'https://{bucket_name}.s3.amazonaws.com/{file.name}'
        serializer.save(file_name=file.name, file_url=file_url)


class FileListView(generics.ListAPIView):
    queryset = S3File.objects.all()
    serializer_class = S3FileSerializer


class FileDownloadView(APIView):

    def get(self, request, pk):
        try:
            s3_file = S3File.objects.get(pk=pk)

            s3 = boto3.client(
                's3',
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                region_name=settings.AWS_S3_REGION_NAME
            )

            presigned_url = s3.generate_presigned_url(
                'get_object',
                Params={'Bucket': settings.AWS_STORAGE_BUCKET_NAME,
                        'Key': s3_file.file_name},
                ExpiresIn=3600
            )

            return Response({'file_url': presigned_url}, status=status.HTTP_200_OK)
        except S3File.DoesNotExist:
            return Response({'error': 'File not found'}, status=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
