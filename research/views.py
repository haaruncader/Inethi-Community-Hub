from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import ResearchTopic, Comment
from .forms import ResearchTopicForm, CommentForm
from tags.models import Tag
from django.db.models import Q


@login_required
def topic_list(request):
    query = request.GET.get('q', '').strip()
    tag_slug = request.GET.get('tag', '')

    topics = ResearchTopic.objects.all()

    if query:
        topics = topics.filter(
            Q(title__icontains=query) | Q(description__icontains=query)
        )
    if tag_slug:
        topics = topics.filter(tags__slug=tag_slug)

    all_tags = Tag.objects.filter(research_topics__isnull=False).distinct()

    return render(request, 'research/topic_list.html', {
        'topics': topics,
        'all_tags': all_tags,
        'selected_tag': tag_slug,
        'query': query,
    })


@login_required
def topic_detail(request, pk):
    topic = get_object_or_404(ResearchTopic, pk=pk)
    comments = topic.comments.select_related('author')

    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.topic = topic
            comment.author = request.user
            comment.save()
            return redirect('topic_detail', pk=pk)
    else:
        form = CommentForm()

    return render(request, 'research/topic_detail.html', {
        'topic': topic,
        'comments': comments,
        'form': form,
    })


@login_required
def topic_create(request):
    if request.user.role not in ('researcher', 'admin'):
        messages.error(request, "Only researchers and admins can post research topics.")
        return redirect('topic_list')

    if request.method == 'POST':
        form = ResearchTopicForm(request.POST)
        if form.is_valid():
            topic = form.save(commit=False)
            topic.author = request.user
            topic.save()
            messages.success(request, "Research topic posted.")
            return redirect('topic_detail', pk=topic.pk)
    else:
        form = ResearchTopicForm()

    return render(request, 'research/topic_form.html', {'form': form})


@login_required
def topic_delete(request, pk):
    topic = get_object_or_404(ResearchTopic, pk=pk)
    if not (request.user == topic.author or request.user.role == 'admin'):
        messages.error(request, "You don't have permission to delete this topic.")
        return redirect('topic_detail', pk=pk)

    if request.method == 'POST':
        topic.delete()
        messages.success(request, "Research topic deleted.")
        return redirect('topic_list')
    return redirect('topic_detail', pk=pk)



@login_required
def comment_edit(request, pk):
    comment = get_object_or_404(Comment, pk=pk)

    if not (request.user == comment.author or request.user.role == 'admin'):
        messages.error(request, "You don't have permission to edit this comment.")
        return redirect('topic_detail', pk=comment.topic.pk)

    if request.method == 'POST':
        form = CommentForm(request.POST, instance=comment)
        if form.is_valid():
            form.save()
            messages.success(request, "Comment updated.")
            return redirect('topic_detail', pk=comment.topic.pk)
    else:
        form = CommentForm(instance=comment)

    return render(request, 'research/comment_form.html', {
        'form': form,
        'comment': comment,
    })

@login_required
def comment_delete(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    if not (request.user == comment.author or request.user.role == 'admin'):
        messages.error(request, "You don't have permission to delete this comment.")
        return redirect('topic_detail', pk=comment.topic.pk)

    topic_pk = comment.topic.pk
    if request.method == 'POST':
        comment.delete()
        messages.success(request, "Comment removed.")
    return redirect('topic_detail', pk=topic_pk)

@login_required
def topic_create(request):
    if request.user.role not in ('researcher', 'admin'):
        messages.error(request, "Only researchers and admins can post research topics.")
        return redirect('topic_list')

    if request.method == 'POST':
        form = ResearchTopicForm(request.POST, request.FILES)   # ← request.FILES added
        if form.is_valid():
            topic = form.save(commit=False)
            topic.author = request.user
            topic.save()
            messages.success(request, "Research topic posted.")
            return redirect('topic_detail', pk=topic.pk)
    else:
        form = ResearchTopicForm()

    return render(request, 'research/topic_form.html', {'form': form})

@login_required
def topic_create(request):
    if request.user.role not in ('researcher', 'admin'):
        messages.error(request, "Only researchers and admins can post research topics.")
        return redirect('topic_list')

    if request.method == 'POST':
        form = ResearchTopicForm(request.POST, request.FILES)
        if form.is_valid():
            topic = form.save(commit=False)
            topic.author = request.user
            topic.save()
            messages.success(request, "Research topic posted.")
            return redirect('topic_detail', pk=topic.pk)
    else:
        form = ResearchTopicForm()

    return render(request, 'research/topic_form.html', {'form': form})


@login_required
def topic_edit(request, pk):
    topic = get_object_or_404(ResearchTopic, pk=pk)

    if request.user != topic.author:
        messages.error(request, "Only the creator can edit this topic.")
        return redirect('topic_detail', pk=pk)

    if request.method == 'POST':
        form = ResearchTopicForm(request.POST, request.FILES, instance=topic)
        if form.is_valid():
            form.save()
            messages.success(request, "Research topic updated.")
            return redirect('topic_detail', pk=pk)
    else:
        form = ResearchTopicForm(instance=topic)

    return render(request, 'research/topic_form.html', {'form': form, 'editing': True})
