from rest_framework import serializers
from .models import Task
from django.utils import timezone


class TaskSerializer(serializers.ModelSerializer):
    """
    Complete serializer for Task model with all fields.
    Includes read-only calculated fields and validation.
    """
    
    is_overdue = serializers.BooleanField(read_only=True)
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Task
        fields = [
            "id",
            "title",
            "description",
            "status",
            "priority",
            "due_date",
            "user",
            "is_overdue",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "user", "created_at", "updated_at", "is_overdue"]

    def validate_due_date(self, value):
        """
        Validate that the due date is not set in the past.
        
        Args:
            value: The due date value to validate
            
        Returns:
            datetime: The validated due date
            
        Raises:
            ValidationError: If the due date is in the past
        """
        if value and value < timezone.now():
            raise serializers.ValidationError("Due date cannot be in the past")
        return value


class TaskCreateSerializer(serializers.ModelSerializer):
    """
    Serializer specifically for creating new tasks.
    Contains only the fields necessary for task creation.
    """
    
    class Meta:
        model = Task
        fields = ["title", "description", "status", "priority", "due_date"]


class TaskUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating existing tasks.
    Allows modification of task fields while maintaining data integrity.
    """
    
    class Meta:
        model = Task
        fields = ["title", "description", "status", "priority", "due_date"]


class TaskStatusUpdateSerializer(serializers.ModelSerializer):
    """
    Specialized serializer for updating only the task status field.
    Used for partial updates focusing on status changes.
    """
    
    class Meta:
        model = Task
        fields = ["status"]


class TaskListSerializer(serializers.ModelSerializer):
    """
    Simplified serializer for task listing operations.
    Provides essential task information for list views to optimize performance.
    """
    
    is_overdue = serializers.BooleanField(read_only=True)

    class Meta:
        model = Task
        fields = ["id", "title", "status", "priority", "due_date", "is_overdue"]