from django.urls import path
from . import views

app_name = 'messaging'

urlpatterns = [
    path('inbox/', views.inbox_view, name='inbox'),
    path('conversation/<int:pk>/', views.conversation_view, name='conversation'),
    path('message/<int:message_pk>/delete/', views.delete_message_view, name='delete_message'),
    path('start/<int:product_pk>/', views.start_conversation_view, name='start_conversation'),
    path('start-direct/<str:student_id>/', views.start_direct_conversation_view, name='start_direct'),
    path('new/<str:student_id>/', views.new_conversation_view, name='new_conversation'),
    path('contact-admin/', views.contact_admin_view, name='contact_admin'),
]
