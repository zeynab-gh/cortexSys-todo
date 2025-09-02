from rest_framework import serializers
from .models import Task
from django.utils import timezone


class TaskSerializer(serializers.ModelSerializer):
    """Serializer for Task model with all fields"""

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
        """Validate that due_date is not in the past"""
        if value and value < timezone.now():
            raise serializers.ValidationError("Due date cannot be in the past")
        return value


class TaskCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating tasks"""

    class Meta:
        model = Task
        fields = ["title", "description", "status", "priority", "due_date"]


class TaskUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating tasks"""

    class Meta:
        model = Task
        fields = ["title", "description", "status", "priority", "due_date"]


class TaskStatusUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating task status only"""

    class Meta:
        model = Task
        fields = ["status"]


class TaskListSerializer(serializers.ModelSerializer):
    """Simplified serializer for task listing"""

    is_overdue = serializers.BooleanField(read_only=True)

    class Meta:
        model = Task
        fields = ["id", "title", "status", "priority", "due_date", "is_overdue"]
