from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from .models import Reguser
from django.contrib.auth.models import Group
from django.contrib.auth.admin import GroupAdmin

class CustomUserAdmin(UserAdmin):
    # 1. 列表页显示字段：增加了自定义的 group_names
    list_display = ('username', 'email', 'first_name', 'last_name', 'group_names', 'is_staff', 'is_active')
    
    # 2. 右侧过滤器：增加“按组过滤”
    list_filter = ('groups', 'is_staff', 'is_active')
    
    # 3. 搜索框
    search_fields = ('username', 'email', 'first_name', 'last_name', 'mobile')

    # 4. 自定义显示“组名”的方法
    def group_names(self, obj):
        # 获取该用户所属的所有组，并用逗号拼接
        return ", ".join([group.name for group in obj.groups.all()])
    
    # 设置列的表头名称
    group_names.short_description = "所属用户组"

    # 5. 在用户详情页，把自定义的 mobile 和 country 字段加进去
    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('mobile', 'country')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Additional Info', {'fields': ('mobile', 'country')}),
    )

admin.site.register(Reguser, CustomUserAdmin)

# 创建一个内联类，用于显示属于该组的用户
class UserInGroupInline(admin.TabularInline):
    model = Reguser.groups.through
    verbose_name = "该组包含的用户"
    verbose_name_plural = "该组包含的用户"
    extra = 0 # 不显示空白行
    readonly_fields = ('reguser',) # 设置为只读，只能在用户页面分配，防止在组页面误加
    
    # 自定义显示字段
    def reguser(self, instance):
        return instance.reguser.username
    reguser.short_description = "用户名"

# 取消默认的 Group 注册
admin.site.unregister(Group)

# 重新注册 Group，并挂载内联组件
@admin.register(Group)
class CustomGroupAdmin(GroupAdmin):
    inlines = [UserInGroupInline]