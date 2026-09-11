from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from accounts.models import User
from adverts.models import Advert
from surveys.models import Survey


@login_required
def community_stats(request):
    stats = {
        'researcher_count': User.objects.filter(role='researcher').count(),
        'user_count': User.objects.count(),
        'job_count': Advert.objects.count(),
        'survey_count': Survey.objects.count(),
    }
    return render(request, 'community_stats.html', {'stats': stats})