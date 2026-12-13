from decimal import Decimal

from django import template


register = template.Library()


@register.filter
def money(value):
    """
    Formats an amount the Swiss way, ``1’234.50``. The amounts are always
    CHF, so no currency is shown.
    """
    if value in {None, ""}:
        return ""
    return f"{Decimal(value):,.2f}".replace(",", "’")
