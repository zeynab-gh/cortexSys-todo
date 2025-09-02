from django.urls import path
from .views import register_user, login_user, user_update, logout_user

urlpatterns = [
    path("register/", register_user, name="register"),
    path("login/", login_user, name="login"),
    path("update/", user_update, name="update"),
    path("logout/", logout_user, name="logout"),
]
# - POST /api/auth/register/ → Register new user -
# - POST /api/auth/login/ → Login and get JWT token-
# - PUT /api/tasks// → Update task-
# - DELETE /api/tasks// → Delete task
# - GET /api/tasks/ → List user tasks
# - POST /api/tasks/ → Create new task
