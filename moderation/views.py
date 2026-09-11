from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.contenttypes.models import ContentType
from .models import Report
from .forms import ReportForm


@login_required
def report_content(request, app_label, model_name, object_id):
    content_type = get_object_or_404(ContentType, app_label=app_label, model=model_name)
    target = get_object_or_404(content_type.model_class(), pk=object_id)

    if request.method == 'POST':
        form = ReportForm(request.POST)
        if form.is_valid():
            report = form.save(commit=False)
            report.reporter = request.user
            report.content_type = content_type
            report.object_id = object_id
            report.save()
            messages.success(request, "Report submitted. An admin will review it.")
            return redirect(request.META.get('HTTP_REFERER', 'landing'))
    else:
        form = ReportForm()

    return render(request, 'moderation/report_form.html', {'form': form, 'target': target})