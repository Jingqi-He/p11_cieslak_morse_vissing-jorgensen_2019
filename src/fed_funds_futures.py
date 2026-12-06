"""Load fed funds futures and turn prices into expected policy-rate changes.

Not used by Part D's outputs: the paper's Table 9 uses only the fed funds
target. Kept for futures-based work such as the paper's Table 5.

There is no free source of daily historical fed funds futures, so this module
reads a manually supplied file, ``data_manual/fed_funds_futures.csv``. The
expected layout is one row per trading day::

    date,ff1,ff2,ff3,...
    1994-01-03,97.00,96.95,96.90,...

``ffk`` is the settlement price of the generic contract for the k-th calendar
month counting the current month as 1 (Bloomberg's ``FF1 Comdty``,
``FF2 Comdty``, ...). The implied rate is ``100 - price`` and refers to the
*average effective* fed funds rate over the contract month.

Two quantities are built from it:

- ``expected_change``: the change in the policy rate the market expected, as of
  a base date, through a later end date. It uses the contract for the month
  *after* the end date's month by default, since that month's average is
  fully post-decision when the end date is an FOMC announcement.
- ``kuttner_surprise``: the unexpected part of the decision on an announcement
  day, following Kuttner (2001) with the Gurkaynak-Sack-Swanson (2005)
  convention of switching to the next-month contract when the announcement is
  in the last seven days of the month.

Both are approximations and inherit the gap between the effective rate and
the target (small, but visible in parts of the range period). The Part D
documentation lists these caveats.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from settings import config

MANUAL_DATA_DIR = config("MANUAL_DATA_DIR")
FUTURES_FILENAME = "fed_funds_futures.csv"
LATE_MONTH_DAYS = 7


def validate_futures(df):
    """Check the layout and price range of a futures DataFrame; return it sorted."""
    cols = [c for c in df.columns if c.startswith("ff")]
    if not cols:
        raise ValueError("Futures data needs columns ff1, ff2, ...")
    expected = [f"ff{k}" for k in range(1, len(cols) + 1)]
    if sorted(cols, key=lambda c: int(c[2:])) != expected:
        raise ValueError(f"Futures columns must be consecutive ff1..ffN, got {cols}")
    prices = df[expected]
    # Missing prices (contracts not yet listed) are allowed; only check observed ones.
    bad = (prices <= 80) | (prices > 101)
    n_bad = int(bad.to_numpy().sum())
    if n_bad > 0:
        flat = bad.stack()
        first = flat[flat].index[0]
        raise ValueError(
            f"{n_bad} futures prices outside (80, 101]; these look like rates, "
            f"not prices. First bad entry: {first} = {prices.loc[first]}"
        )
    if df.index.has_duplicates:
        raise ValueError("Duplicate dates in futures data.")
    return df[expected].sort_index()


def load_fed_funds_futures(path=None):
    """Read the manual futures CSV. Raises FileNotFoundError with instructions."""
    path = Path(path) if path is not None else Path(MANUAL_DATA_DIR) / FUTURES_FILENAME
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found. Part D's futures-based columns need daily fed funds "
            "futures settlement prices in this file (columns date, ff1, ff2, ...). "
            "See data_manual/data_README.md."
        )
    df = pd.read_csv(path, parse_dates=["date"]).set_index("date")
    return validate_futures(df)


def implied_rates(futures):
    """Convert prices to implied average rates in percent; columns become r1..rN."""
    rates = 100 - futures
    rates.columns = [f"r{c[2:]}" for c in futures.columns]
    return rates


def _months_between(earlier, later):
    """Whole calendar months from ``earlier``'s month to ``later``'s month."""
    return (later.year - earlier.year) * 12 + (later.month - earlier.month)


def implied_rate_for_month(rates, as_of, target_month):
    """Implied rate, as of date ``as_of``, for the calendar month containing ``target_month``.

    Returns NaN if ``as_of`` is not in ``rates`` or the contract is beyond the
    last available column.
    """
    as_of = pd.Timestamp(as_of)
    target_month = pd.Timestamp(target_month)
    k = _months_between(as_of, target_month) + 1
    if as_of not in rates.index or k < 1 or k > rates.shape[1]:
        return np.nan
    return float(rates.iloc[rates.index.get_loc(as_of), k - 1])


def expected_change(rates, base_level, base_dates, end_dates, following_month=True):
    """Futures-implied expected change in the policy rate from base date to end date.

    Parameters
    ----------
    rates : pd.DataFrame
        Output of ``implied_rates``.
    base_level : pd.Series
        Policy-rate level indexed by date (the target at the base date).
    base_dates, end_dates : sequences of dates
        Window start (as-of) and end dates, aligned element-wise.
    following_month : bool
        Read the contract for the month after the end date's month (default),
        so that the whole contract month comes after a decision announced on
        the end date.

    Returns
    -------
    np.ndarray
        Expected change in percentage points; NaN where inputs are missing.
    """
    base_dates, end_dates = list(base_dates), list(end_dates)
    if len(base_dates) != len(end_dates):
        raise ValueError(
            f"{len(base_dates)} base dates but {len(end_dates)} end dates; they must pair up."
        )
    out = np.full(len(base_dates), np.nan)
    for i, (b, e) in enumerate(zip(base_dates, end_dates)):
        if pd.isna(b) or pd.isna(e):
            continue
        month = (
            pd.Timestamp(e) + pd.offsets.MonthBegin(1)
            if following_month
            else pd.Timestamp(e)
        )
        r = implied_rate_for_month(rates, b, month)
        lvl = base_level.get(pd.Timestamp(b), np.nan)
        out[i] = r - lvl
    return out


def kuttner_surprise(rates, announcement_dates):
    """Unexpected policy-rate change on each announcement day, in percentage points.

    Uses the scaled change in the current-month contract,
    ``D / (D - d) * (r1_t - r1_{t-1})``, where ``d`` is the day of the month
    and ``D`` the number of days in it. In the last ``LATE_MONTH_DAYS`` days
    of a month the unscaled change in the next-month contract is used instead.
    ``t-1`` is the previous row in ``rates``. Announcement dates that are not
    rows of ``rates`` (e.g. a Sunday) are measured on the next available row.

    When ``t-1`` and ``t`` fall in different months, the generic contracts
    roll: last month's ``r2`` is this month's ``r1``. A late-month
    announcement is then measured on that same contract month
    (``r1_t - r2_{t-1}``). An earlier announcement cannot be measured across
    a month boundary and gets NaN.
    """
    rows = []
    idx = rates.index
    for a in pd.DatetimeIndex(pd.to_datetime(list(announcement_dates))):
        pos = idx.searchsorted(a, side="left")
        if pos == 0 or pos >= len(idx):
            rows.append((a, pd.NaT, np.nan, None))
            continue
        t, t_prev = idx[pos], idx[pos - 1]
        rolled = (t_prev.year, t_prev.month) != (t.year, t.month)
        days_in_month = a.days_in_month
        late = a.day > days_in_month - LATE_MONTH_DAYS
        if late:
            if rates.shape[1] < 2:
                rows.append((a, t, np.nan, "r2"))
                continue
            if rolled:
                # The contract that was r2 at t-1 is r1 at t.
                surprise = rates.iloc[pos, 0] - rates.iloc[pos - 1, 1]
            else:
                surprise = rates.iloc[pos, 1] - rates.iloc[pos - 1, 1]
            contract = "r2"
        elif rolled:
            rows.append((a, t, np.nan, "r1"))
            continue
        else:
            scale = days_in_month / (days_in_month - a.day)
            surprise = scale * (rates.iloc[pos, 0] - rates.iloc[pos - 1, 0])
            contract = "r1"
        rows.append((a, t, surprise, contract))
    return pd.DataFrame(
        rows, columns=["announcement_date", "measured_on", "surprise", "contract"]
    )
