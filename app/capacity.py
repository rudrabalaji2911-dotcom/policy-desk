"""Capacity, latency concurrency, and unit pricing estimates (pure math, no I/O)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Load:
    """Traffic, token size, model latency, cache, and token pricing assumptions."""

    users: int = 10_000
    daily_active_share: float = 0.2
    questions_per_active_user: float = 5
    peak_hour_share: float = 0.15
    burst_factor: float = 5
    input_tokens: int = 3_000
    output_tokens: int = 500
    model_seconds: float = 2.0
    cache_hit_share: float = 0.0
    price_input_per_million: float = 0.3
    price_output_per_million: float = 2.5


def estimate(load: Load) -> dict[str, float]:
    """Estimate daily/peak request rates, concurrent model calls, and monthly model cost."""
    # Daily questions = users * active share * questions per active user.
    questions = load.users * load.daily_active_share * load.questions_per_active_user
    # Peak arrival rate = share of daily volume falling in the busiest hour, divided by 3,600 s.
    peak = questions * load.peak_hour_share / 3600
    # Short-window burst arrival rate accounts for uneven spikes inside the peak hour.
    burst = peak * load.burst_factor
    # Only cache misses invoke the chat model.
    calls = questions * (1 - load.cache_hit_share)
    # Daily token volume across all cache-miss model calls.
    input_tokens = calls * load.input_tokens
    output_tokens = calls * load.output_tokens
    # Daily AI bill from per-million input and output token rates.
    cost_day = (
        input_tokens * load.price_input_per_million
        + output_tokens * load.price_output_per_million
    ) / 1_000_000
    return {
        "questions_per_day": questions,
        # Uniform 24-hour average arrival rate (86,400 seconds per day).
        "average_per_second": questions / 86_400,
        "peak_per_second": peak,
        "burst_per_second": burst,
        # Little's law (L = lambda * W): concurrent calls = miss arrival rate * service time.
        "model_calls_in_flight": burst * (1 - load.cache_hit_share) * load.model_seconds,
        "input_tokens_per_day": input_tokens,
        "output_tokens_per_day": output_tokens,
        "model_cost_per_day": cost_day,
        # Standard 30-day billing month projection.
        "model_cost_per_month": cost_day * 30,
    }


def price_per_user(
    model_month: float,
    fixed_month: float,
    users: int,
    gross_margin: float,
) -> dict[str, float]:
    """Compute monthly cost per user and target subscription price for a gross margin."""
    if users <= 0:
        raise ValueError("users must be positive")
    if not 0 <= gross_margin < 1:
        raise ValueError("gross_margin must be in [0, 1)")
    # Spread variable model spend plus fixed infrastructure cost evenly across licensed users.
    cost = (model_month + fixed_month) / users
    # Price so that (price - cost) / price == gross_margin.
    price = cost / (1 - gross_margin)
    return {"cost_per_user": cost, "price_per_user": price}
