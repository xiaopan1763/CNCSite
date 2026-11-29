"""
URL configuration for myweb project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin  # Django自带的后台管理系统
from django.views.generic import TemplateView   # 用于渲染静态模板，如 llms.txt
from django.urls import path, include  # path定义路由，include用于包含其他urls模块
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.sitemaps.views import sitemap
from .sitemaps import StaticViewSitemap
from capability import views as capability_views # 引入视图
from home.views import AboutView, ContactView, DesignGuidelinesView, CaseStudiesView, TermsView, PrivacyView # 引入home应用的视图

sitemaps = {
    'static': StaticViewSitemap,
}

urlpatterns = [
    path('admin/', admin.site.urls),  # 后台管理路由，访问/admin/会进入Django自带的管理后台
    path('', include('home.urls')),  # 把home应用的urls.py文件包含进来，这样才能访问 / 下的路径
    path('user/', include('user.urls')),  # 把user应用的urls.py文件包含进来，这样才能访问 /register/、/login/ 等路径
    path('capabilities/', include('capability.urls')),  # 把capability应用的urls.py文件包含进来，这样才能访问 /capability/ 下的路径
    # 直接在根目录暴露 materials 和 industries
    path('materials/', capability_views.MaterialListView.as_view(), name='materials'),
    path('industries/', capability_views.IndustryListView.as_view(), name='industries'),
    path('finishes/', capability_views.SurfaceFinishListView.as_view(), name='finishes'),
    # 【新增】关于我们与联系我们
    path('about/', AboutView.as_view(), name='about'),
    path('contact/', ContactView.as_view(), name='contact'),
    path('inquiry/', include('inquiry.urls')),
    path('design-guidelines/', DesignGuidelinesView.as_view(), name='design_guidelines'),
    path('case-studies/', CaseStudiesView.as_view(), name='case_studies'),
    path('terms/', TermsView.as_view(), name='terms'),
    path('privacy/', PrivacyView.as_view(), name='privacy'),
    path('blog/', include('blog.urls')), # 把blog应用的urls.py文件包含进来，这样才能访问 /blog/ 下的路径
    path('ckeditor/', include('django_ckeditor_5.urls')),  # 挂载CKEditor5相关URL
    
    # 新增三个GEO优化URL
    # 1.将 /llms.txt 指向你的 llms.txt 文件
    path('llms.txt', TemplateView.as_view(
        template_name='llms.txt',
        content_type='text/plain'
    ), name='llms_txt'),
    # 2.将 /robots.txt 指向你的 robots.txt 文件
    path('robots.txt', TemplateView.as_view(
        template_name='robots.txt',
        content_type='text/plain'
    ), name='robots_txt'),
    # 3.将 /sitemap.xml 指向你的 sitemap.xml 文件
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps},
         name='django.contrib.sitemaps.views.sitemap'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)  # 配置媒体文件的访问路径