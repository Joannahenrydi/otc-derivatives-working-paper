"""Per-unit clean values under deterministic rates and continuous carry."""
from math import exp, log, sqrt
from statistics import NormalDist

N = NormalDist().cdf


def futures_quote(spot, rate, yield_rate, maturity):
    """Daily-settled quote under deterministic rates, not the contract PV."""
    return spot * exp((rate - yield_rate) * maturity)


def forward_pv(spot, strike, rate, yield_rate, maturity):
    return exp(-rate * maturity) * (futures_quote(spot, rate, yield_rate, maturity) - strike)


def swap_pv(periods, fixed_rate, notional):
    """Receive projected floating coupons; each row is (accrual, forward, discount)."""
    return notional * sum(accrual * (forward - fixed_rate) * discount
                          for accrual, forward, discount in periods)


def option_pv(spot, strike, rate, yield_rate, maturity, volatility, side):
    if side not in ('call', 'put') or min(spot, strike) <= 0 or min(maturity, volatility) < 0:
        raise ValueError("Invalid European option terms")
    sign = 1 if side == 'call' else -1
    forward = futures_quote(spot, rate, yield_rate, maturity)
    width = volatility * sqrt(maturity)
    discount = exp(-rate * maturity)
    if width == 0:
        return discount * max(sign * (forward - strike), 0)
    d1 = log(forward / strike) / width + width / 2
    return sign * discount * (forward * N(sign * d1) - strike * N(sign * (d1 - width)))


def variation_margin(settlements, quantity, multiplier):
    """Signed daily settlement transfers in quote currency for a fixed position."""
    return [quantity * multiplier * (today - yesterday)
            for yesterday, today in zip(settlements, settlements[1:])]


def swap_legs(fixed_periods, float_periods, discount, projection, fixed_rate, notional):
    """Return signed discounted coupons for a payer-fixed swap, before first reset.

    Each supplied schedule row is (start, end, payment, year_fraction), in years.
    Curve callables return discount factors from valuation time.
    """
    legs = []
    for schedule, floating in ((fixed_periods, False), (float_periods, True)):
        for start, end, pay, accrual in schedule:
            if not 0 <= start < end <= pay or accrual <= 0:
                raise ValueError("Invalid coupon schedule")
            coupon = projection(start) / projection(end) - 1 if floating else -fixed_rate * accrual
            amount = notional * coupon
            legs.append((pay, amount, amount * discount(pay)))
    return legs


def implied_volatility(price, spot, strike, rate, yield_rate, maturity, side):
    """Invert European option PV for positive maturity by bracketed bisection."""
    if maturity <= 0:
        raise ValueError("Volatility is unidentified at expiry")
    def pv(vol):
        return option_pv(spot, strike, rate, yield_rate, maturity, vol, side)
    floor = pv(0)
    ceiling = spot * exp(-yield_rate*maturity) if side == "call" else strike * exp(-rate*maturity)
    if not floor <= price < ceiling:
        raise ValueError("Price outside finite-volatility bounds")
    if price == floor:
        return 0.0
    low, high = 0., 1.
    while pv(high) < price:
        high *= 2
    for _ in range(80):
        mid = (low + high) / 2
        if pv(mid) < price:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def spot_greeks(value, spot, bump):
    """Central differences for delta and gamma using a caller-supplied PV function."""
    if not 0 < bump < spot:
        raise ValueError("Require positive spot bump smaller than spot")
    up, base, down = value(spot + bump), value(spot), value(spot - bump)
    return (up-down)/(2*bump), (up-2*base+down)/bump**2
