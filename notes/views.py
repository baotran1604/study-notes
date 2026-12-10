from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import identify_hasher
from django.shortcuts import get_object_or_404, redirect, render
# FIX (A05): enable this import and the four @never_cache lines below.
# from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from .forms import NoteForm, RegistrationForm
from .models import Note, SessionEvent


@require_http_methods(["GET", "POST"])
def register(request):
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("login")
    else:
        form = RegistrationForm()

    return render(request, "notes/register.html", {"form": form})


# A05: private pages have no cache policy.
# FIX (A05):
# @never_cache
@login_required
@require_http_methods(["GET", "POST"])
def notebook(request):
    if request.method == "POST":
        form = NoteForm(request.POST)
        if form.is_valid():
            # Fill in the owner before writing the note to the database.
            note = form.save(commit=False)
            note.owner = request.user
            note.save()
            return redirect("note", pk=note.pk)
    else:
        form = NoteForm()

    query = request.GET.get("q", "")
    notes = Note.objects.filter(owner=request.user).order_by("-created", "-pk")
    if query:
        # The ORM binds the title search as a query parameter.
        notes = notes.filter(title__icontains=query)
    return render(request, "notes/notebook.html", {"form": form, "notes": notes, "q": query})


# @never_cache
@login_required
def note(request, pk):
    entry = get_object_or_404(Note, pk=pk, owner=request.user)
    return render(request, "notes/note.html", {"note": entry})


# @never_cache
@login_required
def account(request):
    hasher = identify_hasher(request.user.password)
    return render(request, "notes/account.html", {"algorithm": hasher.algorithm})


# @never_cache
@login_required
def activity(request):
    events = SessionEvent.objects.filter(user=request.user).order_by("-created", "-pk")[:20]
    return render(request, "notes/activity.html", {"events": events})
