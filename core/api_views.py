import json
from django.http import JsonResponse
from django.views.decorators.http import require_POST, require_GET
from django.apps import apps
from django.core.exceptions import ValidationError
from core.templatetags.markdown_extras import markdown_filter
from core.models import MediaItem
from security.utils import log_security_event

# Allowed models and their whitelisted editable fields for in-situ editing
EDITABLE_WHITELIST = {
    'philosophy.argument': {'title', 'thesis', 'content', 'justifications', 'references', 'is_published'},
    'core.custompage': {'title', 'content', 'meta_description', 'is_published'},
    'core.aboutpage': {'title', 'content', 'meta_description'},
    'core.siteconfiguration': {'site_title', 'tagline', 'meta_description'},
    'projects.project': {'title', 'tagline', 'description', 'platform', 'version', 'is_published'},
}


def staff_required(view_func):
    """Ensure user is logged in and is staff, logging unauthorized probes."""
    def _wrapped(request, *args, **kwargs):
        if not (request.user.is_authenticated and request.user.is_staff):
            username = request.user.get_username() if request.user.is_authenticated else ''
            log_security_event(
                request=request,
                event_type='api_denied',
                severity='high',
                username_attempted=username,
                summary=f"Blocked unauthorized {request.method} to {request.path}",
            )
            return JsonResponse({'status': 'error', 'message': 'Authentication required (staff only).'}, status=403)
        return view_func(request, *args, **kwargs)
    return _wrapped


@require_POST
@staff_required
def live_save(request):
    """
    In-situ live editor save endpoint.
    Accepts JSON payload:
    {
        "model": "philosophy.argument",
        "id": 1,
        "fields": {
            "title": "New Title",
            "content": "# New Markdown Content"
        }
    }
    """
    try:
        data = json.loads(request.body.decode('utf-8'))
    except Exception as e:
        log_security_event(
            request=request,
            event_type='api_tamper',
            severity='medium',
            summary="Invalid JSON payload sent to /api/live-editor/save/",
            details={'error': str(e)[:200]},
        )
        return JsonResponse({'status': 'error', 'message': f'Invalid JSON payload: {str(e)}'}, status=400)

    if not isinstance(data, dict):
        log_security_event(
            request=request,
            event_type='api_tamper',
            severity='medium',
            summary="Non-object JSON payload sent to /api/live-editor/save/",
        )
        return JsonResponse({'status': 'error', 'message': 'Payload must be a JSON object.'}, status=400)

    raw_model = data.get('model')
    object_id = data.get('id')
    fields_data = data.get('fields')

    if not isinstance(raw_model, str) or not isinstance(fields_data, dict):
        log_security_event(
            request=request,
            event_type='api_tamper',
            severity='medium',
            summary="Malformed model or fields type sent to /api/live-editor/save/",
        )
        return JsonResponse({'status': 'error', 'message': "'model' must be a string and 'fields' must be an object."}, status=400)

    model_key = raw_model.strip().lower()

    if model_key not in EDITABLE_WHITELIST:
        log_security_event(
            request=request,
            event_type='api_tamper',
            severity='high',
            summary=f"Disallowed model '{model_key}' targeted via live editor API",
            details={'model': model_key},
        )
        return JsonResponse({
            'status': 'error',
            'message': f'Model {model_key} is not registered for live in-situ editing.'
        }, status=400)

    app_label, model_name = model_key.split('.')
    required_perm = f"{app_label}.change_{model_name}"
    if not (request.user.is_superuser or request.user.has_perm(required_perm)):
        log_security_event(
            request=request,
            event_type='api_denied',
            severity='high',
            summary=f"Staff user '{request.user.username}' lacked '{required_perm}' permission",
            details={'model': model_key, 'object_id': object_id},
        )
        return JsonResponse({'status': 'error', 'message': 'Insufficient model permissions.'}, status=403)

    allowed_fields = EDITABLE_WHITELIST[model_key]
    invalid_fields = set(fields_data.keys()) - allowed_fields
    if invalid_fields:
        log_security_event(
            request=request,
            event_type='api_tamper',
            severity='high',
            summary=f"Disallowed fields attempted on {model_key}: {sorted(invalid_fields)}",
            details={'model': model_key, 'invalid_fields': sorted(invalid_fields)},
        )
        return JsonResponse({
            'status': 'error',
            'message': f'Unauthorized fields for model {model_key}: {sorted(invalid_fields)}'
        }, status=400)

    try:
        model_cls = apps.get_model(app_label, model_name)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': f'Model lookup failed: {str(e)}'}, status=400)

    try:
        obj = model_cls.objects.get(pk=object_id)
    except (model_cls.DoesNotExist, ValueError, TypeError):
        return JsonResponse({'status': 'error', 'message': f'Object {object_id} not found.'}, status=404)

    # Update whitelisted fields
    rendered_fields = {}
    for field_name, field_value in fields_data.items():
        setattr(obj, field_name, field_value)
        # If this field is markdown content, provide the server-rendered HTML preview back
        if field_name in ('content', 'justifications', 'references', 'description'):
            rendered_fields[field_name] = markdown_filter(field_value)

    try:
        obj.full_clean()
    except ValidationError as ve:
        return JsonResponse({'status': 'error', 'message': 'Validation failed', 'errors': ve.message_dict}, status=400)

    obj.save()

    log_security_event(
        request=request,
        event_type='admin_save',
        severity='info',
        summary=f"Live editor updated {model_key} #{object_id}",
        details={'model': model_key, 'object_id': object_id, 'fields': sorted(fields_data.keys())},
    )

    return JsonResponse({
        'status': 'success',
        'message': f'Saved {model_key} #{object_id} successfully.',
        'updated_fields': list(fields_data.keys()),
        'rendered_previews': rendered_fields,
    })


@require_GET
@staff_required
def live_media_list(request):
    """
    Returns media library items for in-situ insertion.
    """
    query = request.GET.get('q', '').strip()
    media_qs = MediaItem.objects.all().order_by('-uploaded_at')
    if query:
        media_qs = media_qs.filter(title__icontains=query)

    items = []
    for m in media_qs[:40]:
        items.append({
            'id': m.id,
            'title': m.title,
            'url': m.file.url if m.file else '',
            'media_type': m.media_type,
            'file_size': m.file_size_display,
            'markdown_embed': m.markdown_embed,
        })

    return JsonResponse({
        'status': 'success',
        'items': items,
    })
