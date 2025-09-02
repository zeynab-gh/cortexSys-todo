from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase, APIClient
from django.contrib.auth import get_user_model
from tasks.models import Task

User = get_user_model()


class TaskAPITestCase(APITestCase):
    def setUp(self):
        """Setup test data"""
        self.client = APIClient()
        
        # Create test users
        self.user1 = User.objects.create_user(
            email='user1@test.com',
            username='user1',
            password='testpass123'
        )
        
        self.user2 = User.objects.create_user(
            email='user2@test.com',
            username='user2',
            password='testpass123'
        )
        
        # Create test tasks
        self.task1 = Task.objects.create(
            title='Task 1',
            description='Description for task 1',
            user=self.user1,
            status=Task.Status.PENDING,
            priority=Task.Priority.MEDIUM
        )
        
        self.task2 = Task.objects.create(
            title='Task 2',
            description='Description for task 2',
            user=self.user1,
            status=Task.Status.COMPLETED,
            priority=Task.Priority.HIGH
        )
        
        self.task3 = Task.objects.create(
            title='Task 3',
            description='Description for task 3',
            user=self.user2,
            status=Task.Status.PENDING,
            priority=Task.Priority.LOW
        )
        
        # URLs
        self.task_list_url = reverse('task-list')
        self.task_detail_url = reverse('task-detail', kwargs={'pk': self.task1.pk})
        self.completed_tasks_url = reverse('task-completed')
        self.pending_tasks_url = reverse('task-pending')
        self.overdue_tasks_url = reverse('task-overdue')
        self.by_priority_url = reverse('task-by-priority')

    def authenticate_user(self, user):
        """Helper method to authenticate user"""
        self.client.force_authenticate(user=user)

    # Test CRUD Operations
    def test_create_task_authenticated(self):
        """Test creating a task by authenticated user"""
        self.authenticate_user(self.user1)
        
        data = {
            'title': 'New Task',
            'description': 'New task description',
            'status': Task.Status.PENDING,
            'priority': Task.Priority.MEDIUM
        }
        
        response = self.client.post(self.task_list_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], 'New Task')
        self.assertEqual(Task.objects.count(), 4)

    def test_create_task_unauthenticated(self):
        """Test creating a task by unauthenticated user should fail"""
        data = {
            'title': 'New Task',
            'description': 'New task description'
        }
        
        response = self.client.post(self.task_list_url, data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_list_tasks_authenticated(self):
        """Test listing tasks for authenticated user"""
        self.authenticate_user(self.user1)
        
        response = self.client.get(self.task_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 2)  # Only user1's tasks

    def test_retrieve_task_owner(self):
        """Test retrieving a task by its owner"""
        self.authenticate_user(self.user1)
        
        response = self.client.get(self.task_detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], self.task1.title)

    def test_retrieve_task_non_owner(self):
        """Test retrieving a task by non-owner should fail"""
        self.authenticate_user(self.user2)
        
        response = self.client.get(self.task_detail_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_task_owner(self):
        """Test updating a task by its owner"""
        self.authenticate_user(self.user1)
        
        data = {'title': 'Updated Task Title'}
        response = self.client.patch(self.task_detail_url, data)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.task1.refresh_from_db()
        self.assertEqual(self.task1.title, 'Updated Task Title')

    def test_update_task_non_owner(self):
        """Test updating a task by non-owner should fail"""
        self.authenticate_user(self.user2)
        
        data = {'title': 'Updated Task Title'}
        response = self.client.patch(self.task_detail_url, data)
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_task_owner(self):
        """Test deleting a task by its owner"""
        self.authenticate_user(self.user1)
        
        response = self.client.delete(self.task_detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Task.objects.count(), 2)

    def test_delete_task_non_owner(self):
        """Test deleting a task by non-owner should fail"""
        self.authenticate_user(self.user2)
        
        response = self.client.delete(self.task_detail_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # Test Custom Actions
    def test_mark_task_completed(self):
        """Test marking a task as completed"""
        self.authenticate_user(self.user1)
        
        mark_completed_url = reverse('task-mark-completed', kwargs={'pk': self.task1.pk})
        response = self.client.post(mark_completed_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.task1.refresh_from_db()
        self.assertEqual(self.task1.status, Task.Status.COMPLETED)

    def test_mark_task_pending(self):
        """Test marking a task as pending"""
        self.authenticate_user(self.user1)
        
        mark_pending_url = reverse('task-mark-pending', kwargs={'pk': self.task2.pk})
        response = self.client.post(mark_pending_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.task2.refresh_from_db()
        self.assertEqual(self.task2.status, Task.Status.PENDING)

    def test_update_task_status(self):
        """Test updating task status via PATCH"""
        self.authenticate_user(self.user1)
        
        update_status_url = reverse('task-update-status', kwargs={'pk': self.task1.pk})
        data = {'status': Task.Status.IN_PROGRESS}
        
        response = self.client.patch(update_status_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.task1.refresh_from_db()
        self.assertEqual(self.task1.status, Task.Status.IN_PROGRESS)

    # Test Filtering Endpoints
    def test_get_completed_tasks(self):
        """Test getting completed tasks"""
        self.authenticate_user(self.user1)
        
        response = self.client.get(self.completed_tasks_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['status'], Task.Status.COMPLETED)

    def test_get_pending_tasks(self):
        """Test getting pending tasks"""
        self.authenticate_user(self.user1)
        
        response = self.client.get(self.pending_tasks_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['status'], Task.Status.PENDING)

    def test_get_tasks_by_priority(self):
        """Test getting tasks filtered by priority"""
        self.authenticate_user(self.user1)
        
        response = self.client.get(f"{self.by_priority_url}?priority={Task.Priority.HIGH}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['priority'], Task.Priority.HIGH)

    def test_get_tasks_by_priority_missing_param(self):
        """Test getting tasks by priority without parameter should fail"""
        self.authenticate_user(self.user1)
        
        response = self.client.get(self.by_priority_url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    # Test Filtering and Searching
    def test_filter_tasks_by_status(self):
        """Test filtering tasks by status"""
        self.authenticate_user(self.user1)
        
        response = self.client.get(f"{self.task_list_url}?status={Task.Status.COMPLETED}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['status'], Task.Status.COMPLETED)

    def test_filter_tasks_by_priority(self):
        """Test filtering tasks by priority"""
        self.authenticate_user(self.user1)
        
        response = self.client.get(f"{self.task_list_url}?priority={Task.Priority.HIGH}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['priority'], Task.Priority.HIGH)

    def test_search_tasks(self):
        """Test searching tasks by title"""
        self.authenticate_user(self.user1)
        
        response = self.client.get(f"{self.task_list_url}?search=Task 1")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['title'], 'Task 1')

    def test_ordering_tasks(self):
        """Test ordering tasks by created date"""
        self.authenticate_user(self.user1)
        
        response = self.client.get(f"{self.task_list_url}?ordering=created_at")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 2)

    def test_task_auto_user_assignment(self):
        """Test that task is automatically assigned to the authenticated user"""
        self.authenticate_user(self.user1)
        
        data = {
            'title': 'Auto User Task',
            'description': 'This should be assigned to user1'
        }
        
        response = self.client.post(self.task_list_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        task = Task.objects.get(id=response.data['id'])
        self.assertEqual(task.user, self.user1)