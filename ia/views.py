from django.shortcuts import render
from django.contrib.auth.decorators import login_required


@login_required(login_url="/account_login/")
def support_ia(request):
    return render(request, "ia.html")
