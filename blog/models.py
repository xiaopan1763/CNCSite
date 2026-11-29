from django.db import models
from django.urls import reverse
from django.utils import timezone
from django_ckeditor_5.fields import CKEditor5Field

class BlogCategory(models.Model):
    name = models.CharField(max_length=50, verbose_name="分类名称")
    slug = models.SlugField(unique=True, verbose_name="URL标识")
    
    class Meta:
        db_table = 'blog_category'
        verbose_name = '博客分类'
        verbose_name_plural = verbose_name
        ordering = ['name']

    def __str__(self):
        return self.name

class Post(models.Model):
    STATUS_CHOICES = (
        ('draft', '草稿'),
        ('published', '发布'),
    )
    
    # 基础信息
    title = models.CharField(max_length=200, verbose_name="文章标题")
    slug = models.SlugField(unique=True, max_length=200, verbose_name="URL标识")
    category = models.ForeignKey(BlogCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='posts', verbose_name="所属分类")
    author = models.CharField(max_length=50, default='Forest Machining Team', verbose_name="作者")
    
    # 封面与列表展示
    cover_image = models.ImageField(upload_to='blog/covers/%Y/%m/', verbose_name="封面图")
    excerpt = models.TextField(max_length=300, verbose_name="文章摘要", help_text="展示在列表页和搜索结果中，建议 150-200 字以内。")
    
    # 正文 (使用 CKEditor5 富文本)
    content = CKEditor5Field(verbose_name="正文内容", config_name='extends')
    
    # SEO / GEO 专项字段 (可选填，不填则默认使用标题和摘要)
    meta_title = models.CharField(max_length=150, blank=True, verbose_name="SEO标题 (留空则用文章标题)")
    meta_description = models.CharField(max_length=255, blank=True, verbose_name="SEO描述 (留空则用摘要)")
    keywords = models.CharField(max_length=200, blank=True, verbose_name="关键词 (逗号分隔)", help_text="用于 GEO 优化，如: CNC machining, aluminum parts")
    
    # 状态控制
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='published', verbose_name="文章状态")
    views = models.IntegerField(default=0, verbose_name="阅读量")
    
    # 时间
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")
    published_at = models.DateTimeField(default=timezone.now, verbose_name="发布时间")

    class Meta:
        db_table = 'blog_post'
        ordering = ['-published_at'] # 默认按发布时间倒序
        verbose_name = '博客文章'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('blog:detail', kwargs={'slug': self.slug})