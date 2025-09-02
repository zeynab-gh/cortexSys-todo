from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'username', 'first_name', 'last_name', 'is_staff', 'is_active', 'date_joined')
    list_filter = ('is_staff', 'is_active', 'date_joined')
    search_fields = ('email', 'username', 'first_name', 'last_name')
    ordering = ('email',)
    
    # تعریف fieldsets - حذف date_joined از فیلدهای قابل ویرایش
    fieldsets = (
        (None, {'fields': ('email', 'username', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login',)}),  # فقط last_login - date_joined حذف شد
    )
    
    # تعریف add_fieldsets برای فرم ایجاد کاربر
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'password1', 'password2'),
        }),
    )
    
    # اضافه کردن فیلدهای فقط خواندنی
    readonly_fields = ('date_joined', 'last_login')
    
    # اگر می‌خواهید فیلدها در لیست قابل ویرایش باشند (اختیاری)
    # list_editable = ('is_active', 'is_staff')