from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _

from notifications.services import notify_user
from .forms import SurveyForm
from .models import Survey, SurveySignup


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


@login_required
def survey_detail(request, pk):
    survey = get_object_or_404(Survey.objects.select_related('researcher'), pk=pk)
    is_researcher_owner = request.user == survey.researcher
    has_signed_up = SurveySignup.objects.filter(
        survey=survey, participant=request.user
    ).exists()

    if request.method == 'POST':
        if is_researcher_owner:
            messages.error(request, _('Researchers cannot sign up for their own survey.'))
        elif has_signed_up:
            messages.info(request, _('You are already signed up for this survey.'))
        elif not survey.is_open:
            messages.error(request, _('This survey is no longer accepting participants.'))
        else:
            SurveySignup.objects.create(survey=survey, participant=request.user)
            notify_user(
                survey.researcher,
                _('%(email)s signed up for your survey: %(title)s') % {
                    'email': request.user.email,
                    'title': survey.title,
                },
                'survey_activity',
                link=f'/surveys/{survey.pk}/',
            )
            messages.success(request, _('You are signed up for this survey!'))
        return redirect('survey_detail', pk=survey.pk)

    return render(request, 'surveys/survey_detail.html', {
        'survey': survey,
        'has_signed_up': has_signed_up,
        'is_researcher_owner': is_researcher_owner,
        'signups': survey.signups.select_related('participant').all() if is_researcher_owner else None,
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
            messages.success(request, _('Survey published successfully!'))
            return redirect('survey_detail', pk=survey.pk)
    else:
        form = SurveyForm()

    return render(request, 'surveys/survey_form.html', {'form': form})


@login_required
def survey_delete(request, pk):
    survey = get_object_or_404(Survey, pk=pk, researcher=request.user)
    if request.method == 'POST':
        survey.delete()
        messages.success(request, _('Survey deleted successfully.'))
    return redirect('profile')


@login_required
def survey_dashboard(request):
    if request.user.role != 'researcher':
        messages.error(request, _('Only researchers can access the researcher survey dashboard.'))
        return redirect('survey_list')

    surveys = Survey.objects.filter(researcher=request.user).prefetch_related('signups__participant')
    return render(request, 'surveys/survey_dashboard.html', {'surveys': surveys})