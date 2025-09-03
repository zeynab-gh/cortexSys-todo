from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AuthViewSet, UserProfileViewSet, LogoutAPIView

# Create router for ViewSets
router = DefaultRouter()
router.register(r'auth', AuthViewSet, basename='auth')
router.register(r'profile', UserProfileViewSet, basename='profile')

urlpatterns = [
    # Include ViewSet routes
    path('api/', include(router.urls)),
    
    # Add APIView for logout functionality
    path('api/auth/logout/', LogoutAPIView.as_view(), name='auth-logout'),
]