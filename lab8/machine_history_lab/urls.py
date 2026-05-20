from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path
from monitoring import views as monitoring_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', monitoring_views.dashboard, name='dashboard'),
    path('readings/', include('monitoring.urls')),
    path('accounts/login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('accounts/signup/', monitoring_views.SignUpView.as_view(), name='signup'),
]
