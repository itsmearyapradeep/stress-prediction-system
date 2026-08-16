"""empattrition URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/1.8/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  url(r'^$', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  url(r'^$', Home.as_view(), name='home')
Including another URLconf
    1. Add a URL to urlpatterns:  url(r'^blog/', include('blog.urls'))
"""
from django.urls import include, path
from django.contrib import admin
from empapp.views import *
from django.views.generic import TemplateView
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.staticfiles.urls import staticfiles_urlpatterns

urlpatterns = [
    path(r'^admin/', (admin.site.urls)),
    path('',index,name="index"),
    path('index/',index,name="index"),
    path('loginv/',loginv,name="loginv"),
    path('logout/',logout,name="logout"),
    path('attrition/',attrition,name="attrition"),
    path('depression/',depression,name="depression"),
    path('work/',work,name="work"),
    path('vwork/',vwork,name="vwork"),
    path('waction/',waction,name="waction"),
    path('staction/',staction,name="staction"),
    path('dpract/',dpract,name="dpract"),
    path('task/',task,name="task"),
    path('vtask/',vtask,name="vtask"),
    path('taction/',taction,name="taction"),
    path('predict/',predict,name="predict"),
    path('vanalysis/',vanalysis,name="vanalysis"),
    path('veanalysis/',veanalysis,name="veanalysis"),
    path('display/',display,name="display"),
    path('department/',department,name="department"),
    path('deptaction/',deptaction,name="deptaction"),
    path('deldept/',deldept,name="deldept"),
    path('employee/',employee,name="employee"),
    path('empaction/',empaction,name="empaction"),
    path('delemp/',delemp,name="delemp"),
    path('deltask/',deltask,name="deltask"),
    path('searchlogin/',searchlogin,name="searchlogin"),
    
    path('emphome/',emphome,name="emphome"),
    path('adminhome/',adminhome,name="adminhome"),
    path('emotion_detection/',emotion_detection,name="emotion_detection"),
    path('emotionaview/',emotionaview,name="emotionaview"),
    


]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
urlpatterns += staticfiles_urlpatterns()
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
urlpatterns += staticfiles_urlpatterns()
