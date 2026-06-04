from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseNotAllowed
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.db.models import Q
from django.conf import settings
from django.core.mail import send_mail

from .models import Event, Attendee
from .forms import EventForm, AttendeeForm, UserRegisterForm

def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return redirect('login')

def send_event_invitation(request, event, attendee):
    invite_url = request.build_absolute_uri(reverse('public_invite', args=[event.invite_token]))
    subject = f"Invitation to {event.title}"
    message = (
        f"Hello {attendee.name},\n\n"
        f"You have been invited to {event.title}.\n\n"
        f"Date: {event.date:%B %d, %Y}\n"
        f"Location: {event.location}\n\n"
        f"Please view the event details and RSVP here:\n{invite_url}\n\n"
        "Thank you."
    )
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [attendee.email],
        fail_silently=False,
    )
    return invite_url

@login_required
def dashboard(request):
    events = Event.objects.filter(organizer=request.user)
    attendees = Attendee.objects.filter(event__organizer=request.user)
    total_events = events.count()
    upcoming_events = events.filter(status='Upcoming').count()
    ongoing_events = events.filter(status='Ongoing').count()
    past_events = events.filter(status='Past').count()
    total_attendees = attendees.count()
    return render(request, 'eventpro/pages/dashboard.html', {
        'events': events, 
        'attendees': attendees,
        'total_events': total_events,
        'upcoming_events': upcoming_events,
        'ongoing_events': ongoing_events,
        'past_events': past_events,
        'total_attendees': total_attendees,
    })

@login_required
def my_events(request):
    events = Event.objects.filter(organizer=request.user)
    return render(request, 'eventpro/pages/my_events.html', {'events': events})

@login_required
def attendees(request):
    attendees = Attendee.objects.filter(event__organizer=request.user).select_related('event')
    return render(request, 'eventpro/pages/attendees.html', {'attendees': attendees})

@login_required
def invitations(request):
    events = Event.objects.filter(organizer=request.user).prefetch_related('attendees')
    invitation_events = [
        {
            'event': event,
            'invite_url': request.build_absolute_uri(reverse('public_invite', args=[event.invite_token])),
            'pending_count': event.attendees.filter(status='Pending').count(),
            'accepted_count': event.attendees.filter(status='Accepted').count(),
        }
        for event in events
    ]
    return render(request, 'eventpro/pages/invitations.html', {'invitation_events': invitation_events})

@login_required
def settings_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        if not username:
            messages.error(request, 'Username is required.')
        elif request.user.__class__.objects.exclude(id=request.user.id).filter(username=username).exists():
            messages.error(request, 'That username is already taken.')
        else:
            request.user.username = username
            request.user.email = email
            request.user.save(update_fields=['username', 'email'])
            messages.success(request, 'Profile updated successfully.')
            return redirect('settings')
    return render(request, 'eventpro/pages/settings.html')

@login_required
def search(request):
    query = request.GET.get('q', '').strip()
    events = Event.objects.none()
    attendees = Attendee.objects.none()
    if query:
        events = Event.objects.filter(organizer=request.user).filter(
            Q(title__icontains=query) |
            Q(location__icontains=query) |
            Q(description__icontains=query) |
            Q(status__icontains=query)
        )
        attendees = Attendee.objects.filter(event__organizer=request.user).filter(
            Q(name__icontains=query) |
            Q(email__icontains=query) |
            Q(status__icontains=query) |
            Q(event__title__icontains=query)
        ).select_related('event')
    return render(request, 'eventpro/pages/search_results.html', {
        'query': query,
        'events': events,
        'attendees': attendees,
    })

@login_required
def add_event(request):
    if request.method == 'POST':
        form = EventForm(request.POST)
        if form.is_valid():
            event = form.save(commit=False)
            event.organizer = request.user
            event.save()
            return redirect('my_events')
    else:
        form = EventForm()
    return render(request, 'eventpro/pages/event_form.html', {'form': form, 'title': 'Add Event'})

@login_required
def edit_event(request, id):
    event = get_object_or_404(Event, id=id, organizer=request.user)
    if request.method == 'POST':
        form = EventForm(request.POST, instance=event)
        if form.is_valid():
            form.save()
            return redirect('my_events')
    else:
        form = EventForm(instance=event)
    return render(request, 'eventpro/pages/event_form.html', {'form': form, 'title': 'Edit Event'})

@login_required
def view_event(request, id):
    """Detail page for a single event used by the 'View' button."""
    event = get_object_or_404(Event, id=id, organizer=request.user)
    attendees = event.attendees.all()
    if request.method == 'POST':
        form = AttendeeForm(request.POST)
        if form.is_valid():
            attendee = form.save(commit=False)
            attendee.event = event
            attendee.save()
            try:
                send_event_invitation(request, event, attendee)
                messages.success(request, f'Invitation sent to {attendee.name}.')
            except Exception:
                messages.error(request, f'{attendee.name} was added, but the invitation email could not be sent.')
            return redirect('view_event', id=event.id)
    else:
        form = AttendeeForm()
    return render(request, 'eventpro/pages/event_detail.html', {'event': event, 'attendees': attendees, 'form': form})

@login_required
def delete_event(request, id):
    event = get_object_or_404(Event, id=id, organizer=request.user)
    if request.method != 'POST':
        # Avoid deleting on GET — redirect to detail or list
        return HttpResponseNotAllowed(['POST'])
    event.delete()
    return redirect('my_events')

@login_required
def invite_event(request, id):
    event = get_object_or_404(Event, id=id, organizer=request.user)
    invite_url = request.build_absolute_uri(reverse('public_invite', args=[event.invite_token]))
    if request.method == 'POST':
        form = AttendeeForm(request.POST)
        if form.is_valid():
            attendee = form.save(commit=False)
            attendee.event = event
            attendee.status = 'Pending'
            attendee.save()
            try:
                send_event_invitation(request, event, attendee)
                messages.success(request, f'Invitation sent to {attendee.name}.')
            except Exception:
                messages.error(request, f'{attendee.name} was added, but the invitation email could not be sent.')
            return redirect('invite_event', id=event.id)
    else:
        form = AttendeeForm()
    return render(request, 'eventpro/pages/invite.html', {'event': event, 'invite_url': invite_url, 'form': form})

@login_required
def add_attendee(request):
    if request.method == 'POST':
        event_id = request.POST.get('event_id')
        name = request.POST.get('name')
        email = request.POST.get('email')
        
        try:
            event = Event.objects.get(id=event_id, organizer=request.user)
            attendee = Attendee.objects.create(
                event=event,
                name=name,
                email=email,
                status='Pending'
            )
            send_event_invitation(request, event, attendee)
            messages.success(request, f'Invitation sent to {name}!')
        except Event.DoesNotExist:
            messages.error(request, 'Event not found.')
        except Exception:
            messages.error(request, 'Error sending invitation.')
    
    return redirect('my_events')

@login_required
def edit_attendee(request, attendee_id):
    attendee = get_object_or_404(Attendee, id=attendee_id, event__organizer=request.user)
    if request.method == 'POST':
        attendee.name = request.POST.get('name', attendee.name)
        attendee.email = request.POST.get('email', attendee.email)
        attendee.status = request.POST.get('status', attendee.status)
        attendee.save()
        messages.success(request, f'{attendee.name} updated successfully!')
        return redirect('view_event', id=attendee.event.id)
    return redirect('view_event', id=attendee.event.id)

@login_required
def delete_attendee(request, attendee_id):
    attendee = get_object_or_404(Attendee, id=attendee_id, event__organizer=request.user)
    event_id = attendee.event.id
    if request.method == 'POST':
        attendee_name = attendee.name
        attendee.delete()
        messages.success(request, f'{attendee_name} removed from event!')
    return redirect('view_event', id=event_id)

def public_invite(request, token):
    event = get_object_or_404(Event, invite_token=token)
    if request.method == 'POST':
        form = AttendeeForm(request.POST)
        if form.is_valid():
            attendee = form.save(commit=False)
            attendee.event = event
            attendee.save()
            return render(request, 'eventpro/public/rsvp_success.html', {'event': event})
    else:
        form = AttendeeForm()
    return render(request, 'eventpro/public/public_invite.html', {'event': event, 'form': form})

def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully.')
            return redirect('dashboard')
        for field_errors in form.errors.values():
            for error in field_errors:
                messages.error(request, error)
    else:
        form = UserRegisterForm()

    return render(request, 'eventpro/auth/register.html', {'form': form})

def user_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            messages.success(request, 'Logged in successfully.')
            return redirect('dashboard')
        for error in form.non_field_errors():
            messages.error(request, error)
    else:
        form = AuthenticationForm()

    return render(request, 'eventpro/auth/login.html', {'form': form})

def user_logout(request):
    from django.contrib.auth import logout
    logout(request)
    return redirect('login')
