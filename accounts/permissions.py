from rest_framework import permissions


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow owners of an object to edit it.
    Read-only permissions are allowed for any request.
    """
    
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request (GET, HEAD, OPTIONS)
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions are only allowed to the owner of the object
        return obj == request.user


class IsAdminUser(permissions.BasePermission):
    """
    Custom permission to only allow admin users to access the view.
    """
    
    def has_permission(self, request, view):
        # Check if user is authenticated and has staff privileges
        return request.user and request.user.is_staff


class IsSameUserOrAdmin(permissions.BasePermission):
    """
    Custom permission to allow users to access their own data or admin users to access any data.
    """
    
    def has_object_permission(self, request, view, obj):
        # Allow access if the object belongs to the user or if the user is an admin
        return obj == request.user or request.user.is_staff