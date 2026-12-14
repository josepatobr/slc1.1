from django.shortcuts import render, get_object_or_404, redirect
from .models import CustomUserChangeForm, CustomUser
from django.contrib.auth.decorators import login_required


@login_required(login_url="/account_login/")
def profile(request, id):
    user = get_object_or_404(CustomUser, id=id)
    return render(request, "profile.html", {"user": user})


@login_required(login_url="/account_login/")
def profile_edit(request, id):
    user_to_edit = get_object_or_404(CustomUser, id=id)
    if request.user.pk != user_to_edit.pk:
        return redirect("home")
    
    if request.method == "POST":
        form = CustomUserChangeForm(request.POST, request.FILES, instance=user_to_edit)
        if form.is_valid():
            form.save()
            return redirect("profile", id=user_to_edit.id)
    else:
        form = CustomUserChangeForm(instance=user_to_edit)
    return render(request, "profile_edit.html", {"form": form, "user": user_to_edit})
