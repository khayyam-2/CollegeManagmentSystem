from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    CustomUser, AdminHOD, Staffs, Courses, Subjects, Students,
    Attendance, AttendanceReport, LeaveReportStudent, LeaveReportStaff,
    FeedBackStudent, FeedBackStaffs, NotificationStudent, NotificationStaffs
)

class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ('email', 'username', 'user_type', 'is_staff', 'is_active')
    list_filter = ('user_type', 'is_staff', 'is_active')
    fieldsets = (
        (None, {'fields': ('email', 'username', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name')}),
        ('Permissions', {
            'fields': ('user_type', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'user_type', 'password1', 'password2', 'is_staff', 'is_active'),
        }),
    )
    search_fields = ('email', 'username')
    ordering = ('email',)
    filter_horizontal = ('groups', 'user_permissions',)

# Custom admin classes for other models
class StaffAdmin(admin.ModelAdmin):
    list_display = ('admin', 'created_at', 'updated_at')
    search_fields = ('admin__email', 'admin__username')

class StudentAdmin(admin.ModelAdmin):
    list_display = ('admin', 'course_id', 'session_year_id', 'created_at')
    list_filter = ('course_id', 'session_year_id')

class CourseAdmin(admin.ModelAdmin):
    list_display = ('course_name', 'created_at', 'updated_at')

# Register models with custom admin classes
admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(AdminHOD)
admin.site.register(Staffs, StaffAdmin)
admin.site.register(Courses, CourseAdmin)
admin.site.register(Subjects)
admin.site.register(Students, StudentAdmin)
admin.site.register(Attendance)
admin.site.register(AttendanceReport)
admin.site.register(LeaveReportStudent)
admin.site.register(LeaveReportStaff)
admin.site.register(FeedBackStudent)
admin.site.register(FeedBackStaffs)
admin.site.register(NotificationStudent)
admin.site.register(NotificationStaffs)