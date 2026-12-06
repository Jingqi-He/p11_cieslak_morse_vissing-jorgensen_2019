"""Check the optional fed funds futures loader and surprise measures."""

import numpy as np
import pandas as pd
import pytest

import fed_funds_futures as fut


def _futures(rates_by_date):
    """Build a price DataFrame from {date: [r1, r2, ...]} implied rates."""
    idx = pd.to_datetime(list(rates_by_date))
    rates = np.array(list(rates_by_date.values()))
    cols = [f"ff{k}" for k in range(1, rates.shape[1] + 1)]
    return pd.DataFrame(100 - rates, index=idx, columns=cols).rename_axis("date")


def test_validate_rejects_rates_instead_of_prices():
    df = pd.DataFrame(
        {"ff1": [5.3], "ff2": [5.2]}, index=pd.to_datetime(["2024-01-02"])
    )
    with pytest.raises(ValueError, match="look like rates"):
        fut.validate_futures(df)


def test_validate_rejects_gaps_in_contract_columns():
    df = pd.DataFrame(
        {"ff1": [94.7], "ff3": [94.8]}, index=pd.to_datetime(["2024-01-02"])
    )
    with pytest.raises(ValueError, match="consecutive"):
        fut.validate_futures(df)


def test_load_missing_file_explains_what_to_provide(tmp_path):
    with pytest.raises(FileNotFoundError, match="data_README"):
        fut.load_fed_funds_futures(tmp_path / "nope.csv")


def test_load_round_trip(tmp_path):
    df = _futures({"2024-01-02": [5.33, 5.30], "2024-01-03": [5.33, 5.28]})
    path = tmp_path / "ff.csv"
    df.reset_index().to_csv(path, index=False)
    out = fut.load_fed_funds_futures(path)
    pd.testing.assert_frame_equal(out, df, check_freq=False)


def test_implied_rate_for_month_across_year_end():
    rates = fut.implied_rates(_futures({"2023-12-14": [5.33, 5.30, 5.20, 5.10]}))
    assert list(rates.columns) == ["r1", "r2", "r3", "r4"]
    assert fut.implied_rate_for_month(
        rates, "2023-12-14", "2023-12-31"
    ) == pytest.approx(5.33)
    assert fut.implied_rate_for_month(
        rates, "2023-12-14", "2024-02-15"
    ) == pytest.approx(5.20)
    assert np.isnan(
        fut.implied_rate_for_month(rates, "2023-12-14", "2024-04-01")
    )  # past r4
    assert np.isnan(
        fut.implied_rate_for_month(rates, "2023-12-15", "2024-01-01")
    )  # no row


def test_expected_change_uses_month_after_end_date():
    rates = fut.implied_rates(_futures({"2023-12-14": [5.33, 5.30, 5.20, 5.10]}))
    base_level = pd.Series([5.375], index=pd.to_datetime(["2023-12-14"]))
    out = fut.expected_change(
        rates,
        base_level,
        [pd.Timestamp("2023-12-14"), pd.NaT],
        [pd.Timestamp("2024-01-31")] * 2,
    )
    assert out[0] == pytest.approx(5.20 - 5.375)  # February contract = r3
    assert np.isnan(out[1])
    same_month = fut.expected_change(
        rates,
        base_level,
        [pd.Timestamp("2023-12-14")],
        [pd.Timestamp("2024-01-31")],
        following_month=False,
    )
    assert same_month[0] == pytest.approx(5.30 - 5.375)


def test_kuttner_surprise_mid_month_recovers_full_move():
    # January has 31 days; cut of 25 bp announced on the 10th, in effect for 21 days
    after = (10 * 5.0 + 21 * 4.75) / 31
    rates = fut.implied_rates(
        _futures({"2024-01-09": [5.0, 5.0], "2024-01-10": [after, 4.75]})
    )
    out = fut.kuttner_surprise(rates, ["2024-01-10"])
    assert out.loc[0, "contract"] == "r1"
    assert out.loc[0, "surprise"] == pytest.approx(-0.25)


def test_kuttner_surprise_late_month_uses_next_contract():
    rates = fut.implied_rates(
        _futures({"2024-01-29": [5.0, 5.0], "2024-01-30": [4.99, 4.75]})
    )
    out = fut.kuttner_surprise(rates, ["2024-01-30"])
    assert out.loc[0, "contract"] == "r2"
    assert out.loc[0, "surprise"] == pytest.approx(-0.25)


def test_kuttner_surprise_weekend_and_edges():
    rates = fut.implied_rates(
        _futures(
            {
                "2024-01-31": [5.0, 5.0],
                "2024-02-01": [5.0, 5.0],
                "2024-03-15": [5.0, 5.0],
                "2024-03-18": [4.9, 4.8],
            }
        )
    )
    out = fut.kuttner_surprise(
        rates, ["2024-03-17", "2024-02-01", "2023-12-01", "2024-06-01"]
    )
    # Sunday announcement measured on Monday
    assert out.loc[0, "measured_on"] == pd.Timestamp("2024-03-18")
    assert out.loc[0, "surprise"] == pytest.approx(31 / 14 * -0.1)
    # Contract roll between t-1 and t: undefined
    assert np.isnan(out.loc[1, "surprise"])
    # Before / after the data
    assert out.loc[2:, "surprise"].isna().all()


def test_expected_change_rejects_unpaired_dates():
    rates = fut.implied_rates(_futures({"2023-12-14": [5.33, 5.30, 5.20, 5.10]}))
    base_level = pd.Series([5.375], index=pd.to_datetime(["2023-12-14"]))
    with pytest.raises(ValueError, match="pair up"):
        fut.expected_change(
            rates, base_level, [pd.Timestamp("2023-12-14")] * 2, [pd.Timestamp("2024-01-31")]
        )


def test_kuttner_surprise_month_end_across_the_contract_roll():
    # Sunday 2024-03-31 announcement, measured Monday 2024-04-01. Friday's r2
    # (the April contract) is Monday's r1, so the surprise compares the two.
    rates = fut.implied_rates(
        _futures({"2024-03-29": [5.33, 5.30], "2024-04-01": [5.05, 5.00]})
    )
    out = fut.kuttner_surprise(rates, ["2024-03-31"])
    assert out.loc[0, "contract"] == "r2"
    assert out.loc[0, "measured_on"] == pd.Timestamp("2024-04-01")
    assert out.loc[0, "surprise"] == pytest.approx(5.05 - 5.30)
