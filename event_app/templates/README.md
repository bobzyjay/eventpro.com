# EventPro Premium Frontend for Django

## Suggested placement
Copy these folders into your Django app:

- `templates/eventpro/base.html`
- `templates/eventpro/components/`
- `templates/eventpro/pages/`
- `templates/eventpro/auth/`
- `templates/eventpro/public/`
- `static/eventpro/js/app.js`

## Map your existing template names
If your views currently render files directly like `dashboard.html`, `my_events.html`, etc., either:

1. Update only the template paths in your Django views, for example:
   - `eventpro/pages/dashboard.html`
   - `eventpro/pages/my_events.html`
   - `eventpro/pages/event_detail.html`
   - `eventpro/pages/event_form.html`
   - `eventpro/pages/invite.html`
   - `eventpro/auth/login.html`
   - `eventpro/auth/register.html`
   - `eventpro/public/public_invite.html`
   - `eventpro/public/rsvp_success.html`

or

2. Copy the page contents back into your current template filenames.

## Backend safety
The UI keeps your existing Django variables and URL names such as:

- `dashboard`
- `my_events`
- `add_event`
- `view_event`
- `edit_event`
- `delete_event`
- `invite_event`
- `delete_attendee`
- `login`
- `register`
- `logout`

It also keeps existing variables like `events`, `event`, `attendees`, `total_events`, `upcoming_events`, `ongoing_events`, `past_events`, `total_attendees`, `invite_url`, `form`, `messages`, and `user`.
