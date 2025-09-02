from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from .models import Task
from .serializers import (
    TaskSerializer, 
    TaskCreateSerializer,
    TaskUpdateSerializer,
    TaskListSerializer,
    TaskStatusUpdateSerializer
)
from .permissions import IsTaskOwner


class TaskViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Task model with CRUD operations
    Supports filtering by status and priority
    """
    
    permission_classes = [IsAuthenticated, IsTaskOwner]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    
    # Filtering options
    filterset_fields = ['status', 'priority']
    search_fields = ['title', 'description']
    ordering_fields = ['created_at', 'updated_at', 'due_date', 'priority']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Return only tasks belonging to the current user"""
        return Task.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        """Return appropriate serializer class based on action"""
        if self.action == 'list':
            return TaskListSerializer
        elif self.action == 'create':
            return TaskCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return TaskUpdateSerializer
        elif self.action == 'update_status':
            return TaskStatusUpdateSerializer
        return TaskSerializer
    
    def perform_create(self, serializer):
        """Automatically set the current user as task owner"""
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['patch'])
    def update_status(self, request, pk=None):
        """Mark task as completed or pending"""
        task = self.get_object()
        serializer = self.get_serializer(task, data=request.data, partial=True)
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def mark_completed(self, request, pk=None):
        """Mark a task as completed"""
        task = self.get_object()
        task.status = Task.Status.COMPLETED
        task.save()
        return Response({'status': 'task marked as completed'})
    
    @action(detail=True, methods=['post'])
    def mark_pending(self, request, pk=None):
        """Mark a task as pending"""
        task = self.get_object()
        task.status = Task.Status.PENDING
        task.save()
        return Response({'status': 'task marked as pending'})
    
    @action(detail=False, methods=['get'])
    def completed(self, request):
        """Get all completed tasks"""
        completed_tasks = self.get_queryset().filter(status=Task.Status.COMPLETED)
        serializer = self.get_serializer(completed_tasks, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def pending(self, request):
        """Get all pending tasks"""
        pending_tasks = self.get_queryset().filter(status=Task.Status.PENDING)
        serializer = self.get_serializer(pending_tasks, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def overdue(self, request):
        """Get all overdue tasks"""
        overdue_tasks = self.get_queryset().filter(is_overdue=True)
        serializer = self.get_serializer(overdue_tasks, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_priority(self, request):
        """Get tasks filtered by priority"""
        priority = request.query_params.get('priority', None)
        if priority:
            tasks = self.get_queryset().filter(priority=priority)
            serializer = self.get_serializer(tasks, many=True)
            return Response(serializer.data)
        return Response(
            {"error": "Priority parameter is required"}, 
            status=status.HTTP_400_BAD_REQUEST
        )