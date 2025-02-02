import boto3
from django.conf import settings
from rest_framework import generics, status, permissions
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from file_manager.models import AssignorS3File
from file_manager.serializers import AssignorS3FileSerializer, AssignorS3FileUpdateSerializer
from rest_framework.views import APIView
from authentication.permissions import IsAdmin, IsDrawee
from drawee.models import Drawee

from django.shortcuts import get_object_or_404
from rest_framework import serializers
from django.core.exceptions import ValidationError, FieldError
from django.db import DatabaseError
from drf_yasg.utils import swagger_auto_schema
from file_manager.schemas import drawee_files_download_response_schema
from utils.pagination import CustomPagination
from urllib.parse import urlparse


class AssignorFileUploadView(generics.CreateAPIView):
    parser_classes = (MultiPartParser, FormParser)
    permission_classes = (permissions.IsAuthenticated,
                          IsAdmin | IsDrawee)

    queryset = AssignorS3File.objects.all()
    serializer_class = AssignorS3FileSerializer

    def create(self, request):
        file = self.request.FILES.get('file')
        if file is None:
            return Response({'error': 'File is required'}, status=status.HTTP_400_BAD_REQUEST)

        bucket_name = settings.AWS_STORAGE_BUCKET_NAME

        try:
            file_key = self._create_file_object(file.name)
            drawee_id = self._get_drawee_id()
        except ValidationError as e:
            return Response(
                {'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST
            )
        except Drawee.DoesNotExist:
            return Response(
                {'detail': 'Drawee not found.'}, status=status.HTTP_404_NOT_FOUND
            )

        file_url = f'https://{bucket_name}.s3.amazonaws.com/{file_key}'

        s3_file_data = {
            'file_name': file.name,
            'file_url': file_url,
            'type': request.data.get('type'),
            'drawee': drawee_id,
        }

        s3_file_serializer = AssignorS3FileSerializer(data=s3_file_data)
        s3_file_serializer.is_valid(raise_exception=True)

        s3 = boto3.client(
            's3',
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_S3_REGION_NAME
        )
        s3.upload_fileobj(file, bucket_name, file_key)

        s3_file_serializer.save()

        return Response(s3_file_serializer.data, status=status.HTTP_201_CREATED)

    def _get_drawee_id(self):
        drawee_id = self.request.data.get('drawee', None)
        if drawee_id:
            return drawee_id

        if self._is_admin_user():
            # return a validation error if the user is not an admin
            raise serializers.ValidationError(
                "Admin have to pass the drawee id."
            )
        drawee_id = (
            Drawee.objects
            .get(user=self.request.user)
            .id

        )
        return drawee_id

    def _create_file_object(self, file_name):
        drawee_id = self.request.data.get('drawee', None)
        if drawee_id:
            return self._get_drawee_cpf_number(file_name, drawee_id=drawee_id)

        if self._is_admin_user():
            # return a validation error if the user is not an admin
            raise serializers.ValidationError(
                "Admin have to pass the drawee id."
            )

        # Here the user is a drawee, so have a drawee relation with this user
        user = self.request.user
        return self._get_drawee_cpf_number(file_name, user=user)

    def _is_admin_user(self):
        return self.request.user.is_superuser or self.request.user.groups.filter(name='admin').exists()

    def _get_drawee_cpf_number(self, file_name, drawee_id=None, user=None):
        if not user and not drawee_id:
            raise ValueError(
                "Either 'id' or 'user' must be provided to fetch the Drawee."
            )
        if user and drawee_id:
            raise ValueError(
                "Only one of 'id' or 'user' can be provided to fetch the Drawee."
            )

        if drawee_id:
            drawee = get_object_or_404(
                Drawee.objects
                .select_related('person')
                .prefetch_related('person__personal_documents'),
                id=drawee_id
            )
        elif user:
            drawee = get_object_or_404(
                Drawee.objects.select_related('person').prefetch_related(
                    'person__personal_documents'),
                user=user
            )

        cpf_document = next(
            (doc for doc in drawee.person.personal_documents.all()
             if doc.type_doc.upper() == 'CPF'),
            None
        )
        if cpf_document:
            identification_number = cpf_document.identification_number
            return f"user_uploads/{identification_number}/{file_name}"


class FileListView(generics.ListAPIView):
    """
    Admin: List all files in database. 
    Drawee: List all files related to drawee in database.
    """
    pagination_class = CustomPagination
    queryset = AssignorS3File.objects.all()
    serializer_class = AssignorS3FileSerializer
    permission_classes = (permissions.IsAuthenticated,
                          IsAdmin | IsDrawee)

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser or user.groups.filter(name='admin').exists():
            return AssignorS3File.objects.filter(is_deleted=False)
        if user.groups.filter(name='drawee').exists():
            return AssignorS3File.objects.filter(assignor__user=user).filter(is_deleted=False)
        return AssignorS3File.objects.none()


class ExtractFileKeyView(APIView):

    def extract_file_key(self, file_url):
        # Parse the URL
        parsed_url = urlparse(file_url)

        # Extract the path and remove the leading '/'
        return parsed_url.path.lstrip('/')


class FileDownloadView(ExtractFileKeyView):
    permission_classes = (permissions.IsAuthenticated,
                          IsAdmin | IsDrawee)

    def get(self, request, id):
        try:
            s3_file = get_object_or_404(
                AssignorS3File, id=id, is_deleted=False)

            s3 = boto3.client(
                's3',
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                region_name=settings.AWS_S3_REGION_NAME
            )

            presigned_url = s3.generate_presigned_url(
                'get_object',
                Params={
                    'Bucket': settings.AWS_STORAGE_BUCKET_NAME,
                    'Key': self.extract_file_key(s3_file.file_url)
                },
                ExpiresIn=3600
            )

            return Response({'file_url': presigned_url}, status=status.HTTP_200_OK)
        except AssignorS3File.DoesNotExist:
            return Response({'error': 'File not found'}, status=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class FileSoftDeleteView(APIView):
    """
    Soft-delete a file by its ID.
    """
    permission_classes = (permissions.IsAuthenticated,
                          IsAdmin | IsDrawee
                          )

    def delete(self, request, id):
        # Retrieve the file object
        s3_file = get_object_or_404(AssignorS3File, id=id, is_deleted=False)

        # Mark as deleted
        s3_file.is_deleted = True
        s3_file.save()

        return Response({'message': 'File marked as deleted successfully.'}, status=status.HTTP_200_OK)


class AssignorFilesDownloadView(ExtractFileKeyView):
    permission_classes = (
        permissions.IsAuthenticated,
        IsAdmin | IsDrawee
    )

    @swagger_auto_schema(**drawee_files_download_response_schema)
    def get(self, request, drawee_id):
        try:
            drawee = get_object_or_404(Drawee, id=drawee_id)
            s3_files = AssignorS3File.objects.filter(
                assignor=drawee, is_deleted=False)

            s3 = boto3.client(
                's3',
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                region_name=settings.AWS_S3_REGION_NAME
            )

            files_data = []

            for s3_file in s3_files:
                presigned_url = s3.generate_presigned_url(
                    'get_object',
                    Params={
                        'Bucket': settings.AWS_STORAGE_BUCKET_NAME,
                        'Key': self.extract_file_key(s3_file.file_url)
                    },
                    ExpiresIn=3600
                )
                file_data = AssignorS3FileSerializer(s3_file).data
                file_data['download_url'] = presigned_url
                files_data.append(file_data)

            return Response(files_data, status=status.HTTP_200_OK)
        except Drawee.DoesNotExist:
            return Response({'error': 'Drawee not found'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        except FieldError as fe:
            return Response({'error': 'Invalid field used in query'}, status=status.HTTP_400_BAD_REQUEST)
        except DatabaseError as de:
            return Response({'error': 'Database connection issue'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class FileUpdateView(generics.UpdateAPIView):
    queryset = AssignorS3File.objects.all()
    serializer_class = AssignorS3FileUpdateSerializer
    permission_classes = (permissions.IsAuthenticated,
                          IsAdmin | IsDrawee)

    def get_object(self):

        file_id = self.kwargs.get('id')
        return get_object_or_404(AssignorS3File, id=file_id, is_deleted=False)

    def patch(self, request, *args, **kwargs):
        return self.partial_update(request, *args, **kwargs)
