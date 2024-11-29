from django.shortcuts import render
import boto3
from django.conf import settings
from rest_framework import generics, status, permissions
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from .models import S3File
from .serializers import S3FileSerializer
from rest_framework.views import APIView
from authentication.permissions import IsAdmin, IsAssignor, IsDrawee
from drawee.models import Drawee
from django.shortcuts import get_object_or_404
from rest_framework import serializers
from django.core.exceptions import ValidationError


class FileUploadView(generics.CreateAPIView):
    parser_classes = (MultiPartParser, FormParser)
    permission_classes = (permissions.IsAuthenticated,
                          IsAdmin | IsDrawee)
    queryset = S3File.objects.all()
    serializer_class = S3FileSerializer

    def create(self, request):
        file = self.request.FILES.get('file')
        if file is None:
            return Response({'error': 'File is required'}, status=status.HTTP_400_BAD_REQUEST)

        bucket_name = settings.AWS_STORAGE_BUCKET_NAME

        try:
            file_name = self._create_file_object(file.name)
        except ValidationError as e:
            return Response(
                {'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST
            )

        file_url = f'https://{bucket_name}.s3.amazonaws.com/{file_name}'

        s3_file_data = {
            'file_name': file.name,
            'file_url': file_url,
            'type': request.data.get('type'),
            'drawee': request.data.get('drawee'),
        }
        s3_file_serializer = S3FileSerializer(data=s3_file_data)
        s3_file_serializer.is_valid(raise_exception=True)

        s3 = boto3.client(
            's3',
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_S3_REGION_NAME
        )
        s3.upload_fileobj(file, bucket_name, file_name)

        s3_file_serializer.save()

        return Response(s3_file_serializer.data, status=status.HTTP_201_CREATED)

    def _create_file_object(self, file_name):
        drawee_id = self.request.data.get('drawee', None)
        if drawee_id:
            return self._get_drawee_cpf_number(file_name, drawee_id)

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
    queryset = S3File.objects.all()
    serializer_class = S3FileSerializer
    permission_classes = (permissions.IsAuthenticated,
                          IsAdmin | IsDrawee)

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser or user.groups.filter(name='admin').exists():
            return S3File.objects.filter(is_deleted=False)
        if user.groups.filter(name='drawee').exists():
            return S3File.objects.filter(drawee__user=user).filter(is_deleted=False)
        return S3File.objects.none()


class FileDownloadView(APIView):
    permission_classes = (permissions.IsAuthenticated,
                          IsAdmin | IsDrawee)

    def get(self, request, id):
        try:
            s3_file = get_object_or_404(S3File, id=id, is_deleted=False)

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


class S3FileSoftDeleteView(APIView):
<<<<<<< HEAD
    """
    Soft-delete a file by its ID.
    """
    permission_classes = (permissions.IsAuthenticated,
                          IsAdmin | IsDrawee
                          )

=======
>>>>>>> 900018e175074983cdcc3a7c9d93bee5036a4bfd
    def delete(self, request, id):
        # Retrieve the file object
        s3_file = get_object_or_404(S3File, id=id, is_deleted=False)

        # Mark as deleted
        s3_file.is_deleted = True
        s3_file.save()

        return Response({'message': 'File marked as deleted successfully.'}, status=status.HTTP_200_OK)
