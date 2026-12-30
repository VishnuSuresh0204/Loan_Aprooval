from .models import Notification


def unread_notifications_context(request):
    """Inject unread notification count and recent unread items for logged-in users/officers."""
    userid = request.session.get('userid')
    if not userid:
        return {
            'unread_notification_count': 0,
            'unread_notifications': [],
            'latest_unread_notification': None,
        }

    qs = Notification.objects.filter(recipient_id=userid, is_read=False).order_by('-created_at')
    count = qs.count()
    items = list(qs[:5])
    return {
        'unread_notification_count': count,
        'unread_notifications': items,
        'latest_unread_notification': items[0] if items else None,
    }
