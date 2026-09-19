from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.contenttypes.models import ContentType
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.translation import gettext as _

from auditlog.models import AuditLog
from auditlog.services import record_action
from adverts.models import Advert
from .models import Report
from .forms import ReportForm


@login_required
def report_content(request, app_label, model_name, object_id):
    content_type = get_object_or_404(ContentType, app_label=app_label, model=model_name)
    model_class = content_type.model_class()
    target = get_object_or_404(model_class, pk=object_id)

    if model_name == 'researchtopic':
        destination = redirect('topic_detail', pk=target.pk)
    elif model_name == 'comment' and hasattr(target, 'topic'):
        destination = redirect('topic_detail', pk=target.topic.pk)
    elif model_name == 'advert':
        destination = redirect('advert_detail', pk=target.pk)
    else:
        destination = redirect('landing')

    # Prevent users from reporting their own content
    author = getattr(target, 'author', None)
    if author == request.user:
        messages.error(request, _('You cannot report your own content.'))
        return destination

    if request.method == 'POST':
        form = ReportForm(request.POST)
        if form.is_valid():
            existing = Report.objects.filter(
                reporter=request.user,
                content_type=content_type,
                object_id=target.pk,
                status=Report.Status.PENDING,
            ).first()
            if existing:
                messages.info(request, _('You already have a pending report for this item.'))
                return destination

            report = form.save(commit=False)
            report.reporter = request.user
            report.content_type = content_type
            report.object_id = target.pk
            report.save()

            item_display = getattr(target, 'title', f'{model_name} #{target.pk}')
            record_action(
                request.user,
                AuditLog.Action.JOB_REPORT_SUBMITTED,
                f"Reported {model_name} '{item_display}' ({target.pk}): {report.reason}",
                object_type=content_type.model.title(),
                object_id=target.pk,
                request=request,
            )
            messages.success(request, _('Report submitted. An admin will review it.'))
            return destination
    else:
        form = ReportForm()
    return render(request, 'moderation/report_form.html', {
        'form': form,
        'target': target,
        'back_url': destination.url,
    })


@login_required
def my_job_reports(request):
    reports = Report.objects.filter(
        reporter=request.user,
        content_type__app_label='adverts',
        content_type__model='advert',
    ).select_related('content_type')
    return render(request, 'moderation/my_job_reports.html', {'reports': reports})


@login_required
def job_reports_admin(request):
    if request.user.role != 'admin':
        messages.error(request, _('Only admins can review job reports.'))
        return redirect('landing')

    query = request.GET.get('q', '').strip()
    status = request.GET.get('status', '').strip()

    advert_type = ContentType.objects.get_for_model(Advert)
    reports = Report.objects.filter(
        content_type=advert_type
    ).select_related('reporter', 'content_type')

    if query:
        search_filter = Q(reason__icontains=query) | Q(reporter__email__icontains=query)
        if query.isdigit():
            search_filter |= Q(object_id=int(query))
        reports = reports.filter(search_filter)
    if status:
        reports = reports.filter(status=status)

    return render(request, 'moderation/job_reports_admin.html', {
        'reports': reports,
        'query': query,
        'selected_status': status,
        'statuses': Report.Status.choices,
    })


@login_required
def update_job_report(request, report_id, new_status):
    if request.user.role != 'admin':
        messages.error(request, _('Only admins can update job reports.'))
        return redirect('landing')
    if new_status not in {Report.Status.REVIEWED, Report.Status.DISMISSED}:
        messages.error(request, _('Invalid report status.'))
        return redirect('job_reports_admin')

    advert_type = ContentType.objects.get_for_model(Advert)
    report = get_object_or_404(Report, pk=report_id, content_type=advert_type)

    report.status = new_status
    report.save(update_fields=['status'])

    advert_title = str(report.content_object) if report.content_object else f'Advert {report.object_id}'
    record_action(
        request.user,
        AuditLog.Action.JOB_REPORT_REVIEWED,
        f"Marked job report #{report.pk} for '{advert_title}' as {report.get_status_display().lower()}.",
        object_type='JobReport',
        object_id=report.pk,
        request=request,
    )
    messages.success(request, _('Job report updated.'))
    return redirect('job_reports_admin')


# Backwards-compatible handlers used by the existing admin review page.
@login_required
def dismiss_report(request, report_id):
    return update_job_report(request, report_id, Report.Status.DISMISSED)


@login_required
def resolve_report(request, report_id):
    return update_job_report(request, report_id, Report.Status.REVIEWED)


@login_required
def delete_reported_content(request, report_id):
    if request.user.role != 'admin':
        messages.error(request, _('Only admins can delete reported content.'))
        return redirect('landing')
    advert_type = ContentType.objects.get_for_model(Advert)
    report = get_object_or_404(Report, pk=report_id, content_type=advert_type)
    advert = report.content_object
    if advert is None:
        messages.info(request, _('The reported job is no longer available.'))
        return redirect('job_reports_admin')

    if request.method != 'POST':
        return render(request, 'moderation/delete_reported_job_confirm.html', {
            'report': report,
            'advert': advert,
        })

    title = advert.title
    advert_id = advert.pk
    advert.delete()
    record_action(
        request.user,
        AuditLog.Action.JOB_DELETED,
        f"Administrator deleted reported job '{title}' ({advert_id}).",
        object_type='Advert',
        object_id=advert_id,
        request=request,
    )
    report.status = Report.Status.REVIEWED
    report.save(update_fields=['status'])
    messages.success(request, _('The reported job was deleted.'))
    return redirect('job_reports_admin')