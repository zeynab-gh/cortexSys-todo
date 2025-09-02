from django.urls import path ,include
from rest_framework.routers import DefaultRouter
from .views import TaskViewSet

router = DefaultRouter()
router.register(r'tasks',TaskViewSet,basename='task')

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TaskViewSet

router = DefaultRouter()
router.register(r'tasks', TaskViewSet, basename='task')

urlpatterns = [
    path('', include(router.urls)),
    
    path('tasks/<int:pk>/update_status/', 
         TaskViewSet.as_view({'patch': 'update_status'}), 
         name='task-update-status'),
    
    path('tasks/<int:pk>/mark_completed/', 
         TaskViewSet.as_view({'post': 'mark_completed'}), 
         name='task-mark-completed'),
    
    path('tasks/<int:pk>/mark_pending/', 
         TaskViewSet.as_view({'post': 'mark_pending'}), 
         name='task-mark-pending'),
    
    path('tasks/completed/', 
         TaskViewSet.as_view({'get': 'completed'}), 
         name='task-completed'),
    
    path('tasks/pending/', 
         TaskViewSet.as_view({'get': 'pending'}), 
         name='task-pending'),
    
    path('tasks/overdue/', 
         TaskViewSet.as_view({'get': 'overdue'}), 
         name='task-overdue'),
    
    path('tasks/by_priority/', 
         TaskViewSet.as_view({'get': 'by_priority'}), 
         name='task-by-priority'),
]

# API endpoints:
# GET    /tasks/                 - List all tasks
# POST   /tasks/                 - Create a new task
# GET    /tasks/{id}/            - Retrieve a task
# PUT    /tasks/{id}/            - Update a task
# PATCH  /tasks/{id}/            - Partial update a task
# DELETE /tasks/{id}/            - Delete a task
# PATCH  /tasks/{id}/update_status/ - Update task status
# POST   /tasks/{id}/mark_completed/ - Mark task as completed
# POST   /tasks/{id}/mark_pending/   - Mark task as pending
# GET    /tasks/completed/       - Get completed tasks
# GET    /tasks/pending/         - Get pending tasks
# GET    /tasks/overdue/         - Get overdue tasks
# GET    /tasks/by_priority/?priority=high - Get tasks by priority
