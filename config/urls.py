from django.urls import path
from claimlens import views

urlpatterns=[path('',views.index),path('api/claims/',views.Claims.as_view()),path('api/claims/<str:claim>/',views.Detail.as_view()),path('api/sessions/',views.Sessions.as_view()),path('api/ask/',views.Ask.as_view()),path('api/sessions/<uuid:sid>/',views.Close.as_view())]
