from .models import Tag

def parse_and_get_tags(tag_string):
    """Takes 'python, django, web dev' and returns a list of Tag objects, creating new ones as needed."""
    if not tag_string:
        return []
    names = [name.strip() for name in tag_string.split(',') if name.strip()]
    tags = []
    for name in names:
        tag, created = Tag.objects.get_or_create(name__iexact=name, defaults={'name': name})
        tags.append(tag)
    return tags