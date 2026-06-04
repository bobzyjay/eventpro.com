from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('my-events/', views.my_events, name='my_events'),
    path('attendees/', views.attendees, name='attendees'),
    path('invitations/', views.invitations, name='invitations'),
    path('settings/', views.settings_view, name='settings'),
    path('search/', views.search, name='search'),
    path('add/', views.add_event, name='add_event'),
    path('add-attendee/', views.add_attendee, name='add_attendee'),
    path('events/<int:id>/', views.view_event, name='view_event'),
    path('events/<int:id>/edit/', views.edit_event, name='edit_event'),
    path('events/<int:id>/delete/', views.delete_event, name='delete_event'),
    path('attendee/<int:attendee_id>/edit/', views.edit_attendee, name='edit_attendee'),
    path('attendee/<int:attendee_id>/delete/', views.delete_attendee, name='delete_attendee'),
    path('events/<int:id>/invite/', views.invite_event, name='invite_event'),
    path('invite/<str:token>/', views.public_invite, name='public_invite'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
]
