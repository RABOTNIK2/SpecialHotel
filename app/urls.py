from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.HotelsIndex.as_view(), name='index'),
    path('login/', views.UserLoginView.as_view(), name='login'),
    path('registration/', views.RegistrationView.as_view(), name='register'),
    path('password-reset/', views.ResetPasswordView.as_view(), name='password_reset'),
    path('password-reset-confirm/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='app/password_reset_confirm.html'), name='password_reset_confirm'),
    path('password-reset-complete/', auth_views.PasswordResetCompleteView.as_view(template_name='app/password_reset_complete.html'), name='password_reset_complete'),
    path('hotel/<int:pk>/delete/<int:del_rev>', views.ReviewDelete.as_view(), name='annihilate'),
    path('hotel/<int:pk>/change/<int:upd_rev>', views.ReviewUpdate.as_view(), name='change'),
    path('hotel/<int:pk>/booking/error_reservation/', views.ErrorView.as_view(), name='error_reservation'),
    path('hotel/<int:pk>/booking', views.ReservationCreate.as_view(), name='reservation'),
    path('hotel/<int:pk>', views.HotelDetail.as_view(), name='detail'),
    path('profile/booking/<int:reserv_pk>/', views.pdf_view, name='pdf'),
    path('profile/update/<int:pk>/', views.UserUpdateView.as_view(), name='update'),
    path('profile/password_change/<int:pk>/', views.UserChangePassword.as_view(), name='password_change'),
    path('profile/password_change_done/<int:pk>', views.UserChangePasswordDone.as_view(), name='password_change_done'),
    path('profile/logout/', views.UserLogoutView.as_view(), name='user_logout'),
    path('profile/<int:pk>', views.UserDetail.as_view(), name='profile'),
]