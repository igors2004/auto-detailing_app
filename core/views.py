from django.http import HttpResponse
from django.shortcuts import render


def home(request):
    return HttpResponse("Witaj w studiu auto detailingu!")