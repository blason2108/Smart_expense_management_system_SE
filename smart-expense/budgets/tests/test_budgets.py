from decimal import Decimal

import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.utils.translation import override

from budgets.models import Budget
from categories.models import Category
from transactions.models import Transaction

pytestmark = pytest.mark.django_db


def budget_data(c, **changes):
    d = {"category": c.pk, "start_date": "2026-10-01", "end_date": "2026-10-31", "limit": "1000", "threshold": 80}
    d.update(changes)
    return d


@pytest.mark.parametrize(
    "change",
    [
        {"limit": "0"},
        {"limit": "-10"},
        {"threshold": 0},
        {"threshold": 101},
        {"end_date": "2026-09-30"},
        {"start_date": "invalid"},
        {"category": ""},
    ],
)
def test_invalid_budget(auth, category, change):
    assert auth.post("/budgets/new/", budget_data(category, **change)).status_code == 200
    assert not Budget.objects.exists()


def test_income_budget_denied(auth, user):
    c = Category.objects.create(owner=user, name="Salary", kind="income")
    assert auth.post("/budgets/new/", budget_data(c)).status_code == 200


def test_budget_lifecycle(auth, user, category):
    assert auth.post("/budgets/new/", budget_data(category)).status_code == 302
    b = Budget.objects.get()
    assert b.spent == 0 and b.status == "On track"
    t = Transaction.objects.create(owner=user, category=category, kind="expense", date="2026-10-20", amount="800")
    assert b.status == "Warning" and b.progress == Decimal("80")
    assert b"Warning" in auth.get("/").content
    t.amount = Decimal("1001")
    t.save()
    assert b.status == "Exceeded"
    assert b"Exceeded" in auth.get("/budgets/").content
    t.date = "2026-11-01"
    t.save()
    assert b.spent == 0
    t.date = "2026-10-01"
    t.amount = Decimal("500")
    t.save()
    assert b.spent == 500
    t.delete()
    assert b.spent == 0
    assert auth.get(f"/budgets/{b.pk}/edit/").status_code == 200
    assert auth.post(f"/budgets/{b.pk}/edit/", budget_data(category, limit="2000")).status_code == 302
    b.refresh_from_db()
    assert b.limit == 2000
    assert auth.get(f"/budgets/{b.pk}/delete/").status_code == 200
    assert auth.post(f"/budgets/{b.pk}/delete/").status_code == 302
    assert not Budget.objects.exists()


def test_budget_preserves_category_type(auth, user, category):
    auth.post("/budgets/new/", budget_data(category))
    assert auth.post(f"/categories/{category.pk}/edit/", {"name": "Food", "kind": "income"}).status_code == 200


@pytest.mark.parametrize(
    "amount,status,bar_value",
    [("500", "on-track", "50.0000"), ("855", "warning", "85.5000"), ("1500", "exceeded", "100")],
)
def test_budget_meter_uses_the_limit_and_preserves_overage(auth, user, category, amount, status, bar_value):
    assert auth.post("/budgets/new/", budget_data(category)).status_code == 302
    Transaction.objects.create(owner=user, category=category, kind="expense", date="2026-10-20", amount=amount)

    with override("de"):
        response = auth.get("/budgets/")
    content = response.content.decode()
    assert f'class="spending-meter budget-meter budget-meter--{status}"' in content
    assert f'value="{bar_value}" max="100"' in content
    if status == "exceeded":
        assert 'aria-valuetext="150,0% of limit used"' in content


def test_other_users_expenses_not_counted(auth, user, other, category):
    b = Budget.objects.create(owner=user, category=category, start_date="2026-10-01", end_date="2026-10-31", limit=1000)
    private = Category.objects.create(owner=other, name="Food", kind="expense")
    Transaction.objects.create(owner=other, category=private, kind="expense", amount=900, date="2026-10-20")
    assert b.spent == 0


@pytest.mark.parametrize("path,context_key", [("/", "budgets"), ("/budgets/", "items")])
def test_budget_rendering_query_count_stays_constant(
    auth, user, category, path, context_key, django_assert_num_queries
):
    budget = Budget.objects.create(
        owner=user, category=category, start_date="2026-10-01", end_date="2026-10-31", limit=100
    )
    Transaction.objects.bulk_create(
        Transaction(owner=user, category=category, kind="expense", date=day, amount=amount)
        for day, amount in [("2026-10-01", 30), ("2026-10-31", 50), ("2026-11-01", 60)]
    )
    with CaptureQueriesContext(connection) as queries:
        response = auth.get(path)
    assert response.status_code == 200
    assert [item.spent for item in response.context[context_key]] == [80]

    Budget.objects.bulk_create(
        Budget(owner=user, category=category, start_date="2026-09-01", end_date="2026-09-30", limit=100)
        for _ in range(4)
    )

    with django_assert_num_queries(len(queries)):
        response = auth.get(path)
    with django_assert_num_queries(0):
        spending = {item.pk: item.spent for item in response.context[context_key]}
    assert spending[budget.pk] == 80
    assert list(spending.values()).count(Decimal("0.00")) == 4
