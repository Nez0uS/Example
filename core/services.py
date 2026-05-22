from django.core.paginator import Paginator

from team_finder.constants import PAGINATE_BY


def paginate_queryset(request, queryset):
    paginator = Paginator(queryset, PAGINATE_BY)
    page_number = request.GET.get('page')
    return paginator.get_page(page_number)
