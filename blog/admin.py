from django.contrib import admin
from django.db import models
from django_ckeditor_5.widgets import CKEditor5Widget
from .models import BlogCategory, Post

@admin.register(BlogCategory)
class BlogCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'author', 'status', 'views', 'published_at')
    list_filter = ('status', 'category', 'published_at')
    search_fields = ('title', 'excerpt', 'content')
    prepopulated_fields = {'slug': ('title',)}
    date_hierarchy = 'published_at'
    
    # 强制正文使用 CKEditor5 富文本编辑器
    formfield_overrides = {
        models.TextField: {'widget': CKEditor5Widget(config_name='extends')},
    }
    
    # 按照区块划分后台编辑界面
    fieldsets = (
        ('基础信息', {
            'fields': ('title', 'slug', 'category', 'author', 'cover_image', 'excerpt')
        }),
        ('正文内容', {
            'fields': ('content',)
        }),
        ('SEO / GEO 优化 (可选)', {
            'fields': ('meta_title', 'meta_description', 'keywords'),
            'classes': ('collapse',), # 默认折叠，保持后台清爽
        }),
        ('状态控制', {
            'fields': ('status', 'views', 'published_at')
        }),
    )