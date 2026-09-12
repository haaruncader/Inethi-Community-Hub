from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _
from auditlog.models import AuditLog
from auditlog.services import record_action

from .forms import SurveyForm
from .models import Survey


def survey_list(request):
    query = request.GET.get('q', '').strip()
    surveys = Survey.objects.select_related('researcher').all()

    if query:
        surveys = surveys.filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(topic__icontains=query)
        )

    return render(request, 'surveys/survey_list.html', {
        'surveys': surveys,
        'query': query,
    })


def survey_detail(request, pk):
    survey = get_object_or_404(Survey.objects.select_related('researcher'), pk=pk)
    is_researcher_owner = request.user.is_authenticated and request.user == survey.researcher

    return render(request, 'surveys/survey_detail.html', {
        'survey': survey,
        'is_researcher_owner': is_researcher_owner,
    })


@login_required
def survey_create(request):
    if request.user.role != 'researcher':
        messages.error(request, _('Only approved researchers can post surveys.'))
        return redirect('survey_list')

    if request.method == 'POST':
        form = SurveyForm(request.POST)
        if form.is_valid():
            survey = form.save(commit=False)
            survey.researcher = request.user
            survey.save()
            record_action(
                request.user,
                AuditLog.Action.SURVEY_CREATED,
                f"Created survey '{survey.title}' ({survey.pk}).",
                object_type='Survey',
                object_id=survey.pk,
                request=request,
            )
            messages.success(request, _('Survey published successfully!'))
            return redirect('survey_detail', pk=survey.pk)
    else:
        form = SurveyForm()

    return render(request, 'surveys/survey_form.html', {'form': form})


@login_required
def survey_delete(request, pk):
    survey = get_object_or_404(Survey, pk=pk, researcher=request.user)
    if request.method == 'POST':
        title = survey.title
        survey_id = survey.pk
        survey.delete()
        record_action(
            request.user,
            AuditLog.Action.SURVEY_DELETED,
            f"Deleted survey '{title}' ({survey_id}).",
            object_type='Survey',
            object_id=survey_id,
            request=request,
        )
        messages.success(request, _('Survey deleted successfully.'))
    return redirect('profile')


@login_required
def survey_dashboard(request):
    if request.user.role != 'researcher':
        messages.error(request, _('Only researchers can access the researcher survey dashboard.'))
        return redirect('survey_list')

    surveys = Survey.objects.filter(researcher=request.user)
    return render(request, 'surveys/survey_dashboard.html', {'surveys': surveys})
