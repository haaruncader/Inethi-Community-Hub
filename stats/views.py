from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from adverts.models import Advert
from surveys.models import Survey

User = get_user_model()


@login_required
def community_stats(request):
    stats = {
        'user_count': User.objects.count(),
        'researcher_count': User.objects.filter(role='researcher').count(),
        'job_count': Advert.objects.count(),
        'survey_count': Survey.objects.count(),
    }
    return render(request, 'community_stats.html', {'stats': stats})