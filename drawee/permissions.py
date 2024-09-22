from rest_framework import permissions

class DraweePermission(permissions.BasePermission):
  def has_permission(self, request, view):
       return False

  def has_object_permission(self, request, view, obj):
    pass
