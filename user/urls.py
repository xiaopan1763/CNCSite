from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from .forms import CustomPasswordResetForm

app_name = 'user'  # 定义命名空间，防止不同应用之间的URL重名冲突

urlpatterns = [
    path('register/', views.register, name='register'),  # path(路径, 视图函数引用, name=别名)
    path('login/', views.login, name='login'),  # 当用户访问/login/时，调用views.login函数
    path('logout/', views.logout, name='logout'),  # /logout/ 对应登出视图
    path('profile/', views.profile, name='profile'),
    path('my-inquiries/', views.my_inquiries, name='my_inquiries'),
    
    # ============================================================
    # 【新增】密码修改
    # ============================================================
    path('password-change/', auth_views.PasswordChangeView.as_view(
        template_name='user/password_change.html',
        success_url='/user/password-change/done/' # 修改成功后跳转的页面
    ), name='password_change'),
    path('password-change/done/', auth_views.PasswordChangeDoneView.as_view(
        template_name='user/password_change_done.html'
    ), name='password_change_done'),

    # ============================================================
    # 【新增】忘记密码找回
    # ============================================================
    # 1. 输入邮箱页面
    path('password-reset/', auth_views.PasswordResetView.as_view(
        template_name='user/password_reset_form.html',
        email_template_name='user/password_reset_email.html', # 邮件正文模板
        subject_template_name='user/password_reset_subject.txt', # 邮件标题模板
        success_url='/user/password-reset/done/',
        form_class=CustomPasswordResetForm
    ), name='password_reset'),
    # 2. 邮件发送成功提示页
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='user/password_reset_done.html'
    ), name='password_reset_done'),
    # 3. 点击邮件链接后，设置新密码的页面 (注意这里的 <uidb64> 和 <token>)
    path('password-reset-confirm/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='user/password_reset_confirm.html',
        success_url='/user/password-reset/complete/'
    ), name='password_reset_confirm'),
    # 4. 密码重置完成页
    path('password-reset/complete/', auth_views.PasswordResetCompleteView.as_view(
        template_name='user/password_reset_complete.html'
    ), name='password_reset_complete'),
]