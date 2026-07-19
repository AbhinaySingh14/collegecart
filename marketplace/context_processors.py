from .models import Category


def categories(request):
    """Make categories available in all templates (for nav/footer)."""
    return {'categories': Category.objects.all()}
