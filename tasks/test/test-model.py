from django.test import TestCase
from django.utils import timezone
from django.contrib.auth import get_user_model
from .models import Task

User = get_user_model()


class TaskModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@test.com',
            username='testuser',
            password='testpass123'
        )
        
        self.task = Task.objects.create(
            title='Test Task',
            description='Test Description',
            user=self.user,
            status=Task.Status.PENDING,
            priority=Task.Priority.MEDIUM
        )

    def test_task_creation(self):
        """Test task creation"""
        self.assertEqual(self.task.title, 'Test Task')
        self.assertEqual(self.task.user, self.user)
        self.assertEqual(self.task.status, Task.Status.PENDING)
        self.assertEqual(self.task.priority, Task.Priority.MEDIUM)
        self.assertIsNotNone(self.task.created_at)

    def test_task_str_representation(self):
        """Test task string representation"""
        self.assertEqual(str(self.task), 'Test Task - Pending')

    def test_task_is_overdue_future_date(self):
        """Test is_overdue with future date"""
        self.task.due_date = timezone.now() + timezone.timedelta(days=1)
        self.task.save()
        self.assertFalse(self.task.is_overdue())

    def test_task_is_overdue_past_date(self):
        """Test is_overdue with past date"""
        self.task.due_date = timezone.now() - timezone.timedelta(days=1)
        self.task.save()
        self.assertTrue(self.task.is_overdue())

    def test_task_is_overdue_completed(self):
        """Test is_overdue with completed task"""
        self.task.due_date = timezone.now() - timezone.timedelta(days=1)
        self.task.status = Task.Status.COMPLETED
        self.task.save()
        self.assertFalse(self.task.is_overdue())

    def test_task_is_overdue_no_due_date(self):
        """Test is_overdue with no due date"""
        self.task.due_date = None
        self.task.save()
        self.assertFalse(self.task.is_overdue())