# admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Profile

# @admin.register(User)
# class CustomUserAdmin(UserAdmin):
#     list_display = ['id', 'email', 'name', 'is_staff', 'is_active']
#     list_filter = ['is_staff', 'is_active', 'is_superuser']
#     search_fields = ['email', 'name']
#     ordering = ['email']  # ✅ Use 'email'
    
#     fieldsets = (
#         (None, {'fields': ('email', 'password')}),
#         ('Personal info', {'fields': ('name',)}),
#         ('Permissions', {
#             'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
#         }),
#         ('Important dates', {'fields': ('last_login', 'date_joined')}),
#     )
    
#     add_fieldsets = (
#         (None, {
#             'classes': ('wide',),
#             'fields': ('email', 'name', 'password1', 'password2'),
#         }),
#     )
    
#     # ✅ These work because PermissionsMixin provides groups/permissions
#     filter_horizontal = ['groups', 'user_permissions']

   
# ✅ Just register the model - NO custom admin needed
admin.site.register(User)
admin.site.register(Profile)