import json
import re
from django.db.models import Q
from django.views.generic import ListView, DetailView
from django.utils import timezone
from .models import Post, BlogCategory

# ============================================================
# 博客列表视图
# ============================================================
class PostListView(ListView):
    model = Post
    template_name = 'blog/list.html'
    context_object_name = 'posts'
    paginate_by = 8  # 每页显示 8 篇（因为首篇单独展示了）

    def get_queryset(self):
        # 只显示已发布的文章，按发布时间倒序
        queryset = Post.objects.filter(status='published').order_by('-published_at')
        
        # 可选：支持按分类过滤
        category_slug = self.request.GET.get('category')
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        
        # 搜索功能
        query = self.request.GET.get('q')
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) | 
                Q(content__icontains=query) |
                Q(excerpt__icontains=query)
            )
            
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = BlogCategory.objects.all()

        # 如果当前不是搜索状态，且在第 1 页，则提取第一篇文章作为 Highlight 大卡片
        if not self.request.GET.get('q') and self.request.GET.get('page', '1') == '1' and not self.request.GET.get('category'):
            all_posts = context['posts']
            if all_posts:
                context['featured_post'] = all_posts[0]
                context['posts'] = all_posts[1:] # 剔除第一篇，剩下的给普通网格
        
        context['current_category'] = self.request.GET.get('category', '')
        context['search_query'] = self.request.GET.get('q', '')
        
        context['canonical_url'] = self.request.build_absolute_uri()
        context['meta_description'] = "Read the latest news, technical guides, and industry insights from the Forest Machining engineering team."

        # 【GEO 优化】集合页结构化数据
        geo_schema = {
            "@context": "https://schema.org",
            "@type": "Blog",
            "name": "Forest Machining Blog",
            "description": context['meta_description'],
            "url": context['canonical_url'],
            "publisher": {
                "@type": "Organization",
                "name": "Forest Machining",
                "logo": {"@type": "ImageObject", "url": "https://guanhaoauto.com/static/image/logo.jpeg"}
            }
        }
        context['geo_schema_json'] = json.dumps(geo_schema, ensure_ascii=False)
        return context


# ============================================================
# 博客详情视图
# ============================================================
class PostDetailView(DetailView):
    model = Post
    template_name = 'blog/detail.html'
    context_object_name = 'post'

    def get_queryset(self):
        # 确保只能访问已发布的文章
        return Post.objects.filter(status='published')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        post = self.object
        
        # 1. 增加阅读量
        post.views += 1
        post.save(update_fields=['views'])

        # 2. 计算阅读时长 (按每分钟阅读 200 个英文单词计算)
        text_content = re.sub(r'<[^>]+>', '', post.content)
        word_count = len(re.findall(r'\w+', text_content))
        post.read_time = max(1, round(word_count / 200))

        # 3. 获取相关文章 (同分类下最新 3 篇)
        context['related_posts'] = Post.objects.filter(
            status='published', category=post.category
        ).exclude(id=post.id)[:3]

        # 4. SEO 配置
        context['canonical_url'] = self.request.build_absolute_uri()
        context['meta_title'] = post.meta_title or post.title
        context['meta_description'] = post.meta_description or post.excerpt

        # 5. 【GEO 优化】博客文章结构化数据 (BlogPosting)
        geo_schema = {
            "@context": "https://schema.org",
            "@type": "BlogPosting",
            "headline": post.title,
            "description": context['meta_description'],
            "image": self.request.build_absolute_uri(post.cover_image.url) if post.cover_image else "",
            "datePublished": post.published_at.isoformat(),
            "dateModified": post.updated_at.isoformat(),
            "author": {
                "@type": "Person",
                "name": post.author
            },
            "publisher": {
                "@type": "Organization",
                "name": "Forest Machining",
                "logo": {"@type": "ImageObject", "url": "https://guanhaoauto.com/static/image/logo.jpeg"}
            },
            "mainEntityOfPage": {
                "@type": "WebPage",
                "@id": context['canonical_url']
            }
        }
        context['geo_schema_json'] = json.dumps(geo_schema, ensure_ascii=False)
        return context