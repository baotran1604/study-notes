from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.core.exceptions import ValidationError
from django.db import connection, transaction, IntegrityError

from .models import Note, SessionEvent


def check_username(username):
    # same rules as django's own User model
    if not username:
        return 'Username is required'
    if len(username) > 150:
        return 'Username can be at most 150 characters'
    try:
        UnicodeUsernameValidator()(username)
    except ValidationError:
        return 'Username can only have letters, digits and @/./+/-/_'
    if User.objects.filter(username=username).exists():
        return 'Username is already taken'
    return None


def registerView(request):
    error = None
    username = ''
    if request.method == 'POST':
        # normalize the same way as django does when it saves the user (for example 'ｏｌｄ' -> 'old')
        username = User.normalize_username(request.POST.get('username', '').strip())
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')

        # FLAW 4 (A07 Identification and Authentication Failures): the only password rule
        # is 4 characters, so weak passwords like "1234" or "password123" are accepted
        if len(password1) < 4:
            error = 'Password must be at least 4 characters'
        # FIX: comment out the 2 lines above and uncomment the lines below,
        # they check the password with django's password validators (AUTH_PASSWORD_VALIDATORS)
        # try:
        #     validate_password(password1, user=User(username=username))
        # except ValidationError as e:
        #     error = ' '.join(e.messages)

        username_error = check_username(username)
        if username_error:
            error = username_error
        elif password1 != password2:
            error = 'Passwords do not match'

        if error is None:
            try:
                with transaction.atomic():
                    User.objects.create_user(username=username, password=password1)
                return redirect('/login/')
            except IntegrityError:
                error = 'Username is already taken'

    return render(request, 'notes/register.html', {'error': error, 'username': username})


@login_required
def homePageView(request):
    error = None
    title = ''
    body = ''
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        body = request.POST.get('body', '').strip()
        if not title:
            error = 'Title is required'
        elif len(title) > 100:
            error = 'Title can be at most 100 characters'
        else:
            Note.objects.create(owner=request.user, title=title, body=body)
            return redirect('/')
        # the form was not valid, title and body are sent back to the form so nothing is lost

    query = request.GET.get('q', '')
    if query:
        # FLAW 3 (A03 Injection): the search text is put straight into the sql query
        with connection.cursor() as cursor:
            cursor.execute(f"SELECT id, title FROM notes_note WHERE owner_id = {request.user.id} AND title LIKE '%{query}%'")
            notes = cursor.fetchall()
        # FIX: comment out the 3 lines above and uncomment the line below (django orm uses parameters)
        # notes = Note.objects.filter(owner=request.user, title__icontains=query).values_list('id', 'title')
    else:
        notes = Note.objects.filter(owner=request.user).values_list('id', 'title')

    return render(request, 'notes/index.html', {'notes': notes, 'q': query, 'error': error, 'title': title, 'body': body})


@login_required
def noteView(request, note_id):
    # FLAW 1 (A01 Broken Access Control): the note is fetched only by its id,
    # so any logged in user can read any note by changing the id in the url
    note = Note.objects.filter(id=note_id).first()
    # FIX: comment out the line above and uncomment the line below
    # note = Note.objects.filter(id=note_id, owner=request.user).first()
    if note is None:
        return render(request, 'notes/not_found.html', status=404)
    return render(request, 'notes/note.html', {'note': note})


@login_required
def activityView(request):
    events = SessionEvent.objects.filter(user=request.user).order_by('-created')
    return render(request, 'notes/activity.html', {'events': events})
