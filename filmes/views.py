from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Movies, Series, Episode


@login_required(login_url="/account_login/")
def movie(request, id):
    user = request.user
    if not (user.is_vip or user.is_beta):
        messages.error(request, "Você precisa ser vip ou beta teste para acessar essa area.")
        return redirect("home")

    movie = get_object_or_404(Movies, id=id)

    return render(request, "movie.html", {"movie": movie})


@login_required(login_url="/account_login/")
def serie(request, id):
    user = request.user
    if not (user.is_vip or user.is_beta):
        messages.error(request, "Você precisa ser vip ou beta teste para acessar essa area.")
        return redirect("home")

    serie_obj = get_object_or_404(Series, id=id)
    episodes = Episode.objects.filter(serie=serie_obj).order_by("id")
    episode = episodes.first()

    contexto = {
        "serie": serie_obj,
        "episodes": episodes,
        "episode": episode,
    }
    return render(request, "serie.html", contexto)