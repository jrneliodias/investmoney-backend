from rest_framework import permissions, status
from rest_framework.response import Response
from assignor.models import Assignor
from billing.models import CobexpressCharge
from rest_framework.views import APIView
from django.db.models import Count
from authentication.permissions import IsAdmin, IsAssignor, IsDrawee
from assignor.models import Assignor
from drawee.models import Drawee

class CobexpressStatusSummaryView(APIView):
    permission_classes = (
        permissions.IsAuthenticated,
        (IsAdmin | IsAssignor | IsDrawee)
    )

    def get(self, request, *args, **kwargs):
        user = request.user
        contract_id = request.query_params.get("contract_id")

        try:
            if user.is_superuser or user.groups.filter(name='admin').exists():
                cobexpress_queryset = CobexpressCharge.objects.all()

            elif user.groups.filter(name='assignor').exists():
                    assignor = Assignor.objects.get(user=user)
                    cobexpress_queryset = CobexpressCharge.objects.filter(
                        assignor=assignor)
                
            elif user.groups.filter(name='drawee').exists():
                drawee = Drawee.objects.get(user=user)
                cobexpress_queryset = CobexpressCharge.objects.filter(
                    drawee=drawee)
                
            if contract_id:
                cobexpress_queryset = cobexpress_queryset.filter(contract_id=contract_id)

            all_status = ['PENDING', 'PAID', 'CANCELED', 'BLOCKED', 'DOWNLOADED']

            cobexpress_count = cobexpress_queryset.count()

            cobexpress_summary = cobexpress_queryset.values(
                'status').annotate(count=Count('status'))

            status_summary = {status: 0 for status in all_status}

            for item in cobexpress_summary:
                status_summary[item['status']] = item['count']

            status_summary['total'] = cobexpress_count
            return Response(status_summary, status=status.HTTP_200_OK)
        except Assignor.DoesNotExist:
             return Response({"detail": "Assignor not found for the current user."}, status=status.HTTP_404_NOT_FOUND)
        except Drawee.DoesNotExist:
             return Response({"detail": "Drawee not found for the current user."}, status=status.HTTP_404_NOT_FOUND)
        except CobexpressCharge.DoesNotExist:
             return Response({"detail": "Cobexpress charge not found for the current user."}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)