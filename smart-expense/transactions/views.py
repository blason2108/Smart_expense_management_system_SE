from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from .forms import FilterForm, TransactionForm
from .models import Transaction
from .services import selected_transactions, totals


@login_required
def index(request):
    form = FilterForm(request.GET, user=request.user)
    qs = selected_transactions(request.user, form)
    page = Paginator(qs, 25).get_page(request.GET.get("page"))
    return render(
        request,
        "transactions/list.html",
        {"form": form, "items": page.object_list, "page_obj": page, **totals(qs)},
    )


@login_required
def edit(request, pk=None):
    item = get_object_or_404(Transaction, pk=pk, owner=request.user) if pk else None
    form = TransactionForm(request.POST if request.method == "POST" else None, instance=item, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("transactions:list")
    return render(request, "form.html", {"form": form, "title": "Edit transaction" if pk else "New transaction"})


@login_required
def delete(request, pk):
    item = get_object_or_404(Transaction, pk=pk, owner=request.user)
    if request.method == "POST":
        item.delete()
        return redirect("transactions:list")
    return render(request, "confirm.html", {"title": "Delete transaction", "item": f"{item.date}: {item.amount}"})
