from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from lists.forms import ExistingListItemForm, ItemForm
from lists.models import List


def home_page(request):
    return render(request, 'home.html', {'form': ItemForm()})


@require_POST
def new_list(request):
    form = ItemForm(data=request.POST)
    if not form.is_valid():
        return render(request, 'home.html', {'form': form})
    owner = request.user if request.user.is_authenticated else None
    form.instance.list = List.objects.create(owner=owner)
    form.save()
    return redirect(form.instance.list)


def view_list(request, list_id):
    # 남의 리스트는 존재 여부도 알리지 않도록 403 대신 404로 답한다.
    our_list = get_object_or_404(
        List, Q(owner=None) | Q(owner=request.user.pk), id=list_id
    )
    if request.method == 'POST':
        form = ExistingListItemForm(for_list=our_list, data=request.POST)
        if form.is_valid():
            form.save()
            return redirect(our_list)
    else:
        form = ExistingListItemForm(for_list=our_list)
    return render(request, 'list.html', {'list': our_list, 'form': form})


def my_lists(request, email):
    if request.user.pk != email:
        raise Http404
    return render(request, 'my_lists.html')
