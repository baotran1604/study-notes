from django.urls import path
from django.contrib.auth.views import LoginView, LogoutView

from notes.views import homePageView, noteView, registerView, activityView

urlpatterns = [
    path('', homePageView, name='index'),
    path('notes/<int:note_id>/', noteView, name='note'),
    path('register/', registerView, name='register'),
    path('login/', LoginView.as_view(template_name='notes/login.html'), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('activity/', activityView, name='activity'),
]
