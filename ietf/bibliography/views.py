from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Count
from django.http import Http404
from django.shortcuts import get_object_or_404, render
from wagtail.admin.auth import require_admin_access
from wagtail.models import Page

from .models import BibliographyItem


def _get_referenced_content_type(content_type_id):
    """
    Return the content type, as long as at least one bibliography item
    references an object of that type.
    """
    content_type = get_object_or_404(ContentType, pk=content_type_id)
    if not BibliographyItem.objects.filter(content_type=content_type).exists():
        raise Http404
    return content_type


@require_admin_access
def referenced_types(request):
    content_types = (
        BibliographyItem.objects.exclude(content_type=None)
        .order_by()
        .values_list("content_type")
        .distinct()
        .annotate(num=Count("content_type"))
        .order_by("-num")
    )
    return render(
        request,
        "bibliography/referenced_types.html",
        {
            "types": [
                (ContentType.objects.get(pk=type_id), count)
                for type_id, count in content_types
            ]
        },
    )


@require_admin_access
def referenced_objects(request, content_type_id):
    content_type = _get_referenced_content_type(content_type_id)
    object_ids = (
        BibliographyItem.objects.filter(content_type=content_type)
        .order_by()
        .values_list("object_id")
        .distinct()
        .annotate(num=Count("object_id"))
        .order_by("-num")
    )
    objects = []
    for object_id, count in object_ids:
        try:
            obj = content_type.get_object_for_this_type(id=object_id)
        except ObjectDoesNotExist:
            # The referenced object was deleted
            continue
        objects.append((obj, count))
    return render(
        request,
        "bibliography/referenced_objects.html",
        {
            "title": content_type._meta.verbose_name,
            "content_type_id": content_type_id,
            "objects": objects,
        },
    )


@require_admin_access
def referencing_pages(request, content_type_id, object_id):
    content_type = _get_referenced_content_type(content_type_id)
    # Only objects that are referenced by a bibliography item can be viewed
    page_ids = BibliographyItem.objects.filter(
        content_type=content_type, object_id=object_id
    ).values_list("page", flat=True)
    if not page_ids:
        raise Http404
    try:
        obj = content_type.get_object_for_this_type(id=object_id)
    except ObjectDoesNotExist:
        raise Http404 from None
    pages = Page.objects.filter(pk__in=page_ids)
    return render(
        request,
        "bibliography/referencing_pages.html",
        {"title": obj.__str__(), "pages": pages},
    )
