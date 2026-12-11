import pytest

from accounts.models import User
from budgets.models import Budget
from categories.models import Category
from transactions.models import Transaction

pytestmark = pytest.mark.django_db


def assert_required_error(response, field):
    assert response.status_code == 200
    form = response.context["form"]
    assert form.is_bound
    assert form.has_error(field, "required")
    assert b"This field is required." in response.content


def test_empty_registration_displays_errors(client):
    path = "/accounts/register/"
    assert not client.get(path).context["form"].is_bound

    assert_required_error(client.post(path, {}), "username")
    assert not User.objects.exists()


@pytest.mark.parametrize(
    "path,field,model",
    [
        ("/categories/new/", "name", Category),
        ("/transactions/new/", "amount", Transaction),
        ("/budgets/new/", "limit", Budget),
    ],
)
def test_empty_create_displays_errors(auth, path, field, model):
    assert not auth.get(path).context["form"].is_bound

    assert_required_error(auth.post(path, {}), field)
    assert not model.objects.exists()


@pytest.mark.parametrize(
    "app,field",
    [("categories", "name"), ("transactions", "amount"), ("budgets", "limit")],
)
def test_empty_edit_displays_errors_without_changing_the_record(auth, user, category, app, field):
    transaction = Transaction.objects.create(
        owner=user, category=category, kind=Category.EXPENSE, amount=10, date="2026-10-01"
    )
    budget = Budget.objects.create(
        owner=user, category=category, start_date="2026-10-01", end_date="2026-10-31", limit=100
    )
    record = {"categories": category, "transactions": transaction, "budgets": budget}[app]
    path = f"/{app}/{record.pk}/edit/"
    original_value = getattr(record, field)

    assert not auth.get(path).context["form"].is_bound
    assert_required_error(auth.post(path, {}), field)

    record.refresh_from_db()
    assert getattr(record, field) == original_value
