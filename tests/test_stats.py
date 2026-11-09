import numpy as np
import pandas as pd
import pytest

from src.stats import (
    benjamini_hochberg,
    bias_corrected_cramers_v,
    collision_bootstrap,
    fit_logistic_gee,
)


def make_clustered_data():
    return pd.DataFrame(
        {
            "collision_id": [
                "A", "A",
                "B", "B", "B",
                "C",
                "D", "D",
            ],
            "severe": [
                1, 0,
                1, 1, 0,
                0,
                1, 0,
            ],
        }
    )


def test_collision_bootstrap_is_reproducible():
    data = make_clustered_data()

    statistic = lambda frame: frame["severe"].mean()

    first = collision_bootstrap(
        data=data,
        statistic=statistic,
        n_resamples=100,
        seed=42,
    )

    second = collision_bootstrap(
        data=data,
        statistic=statistic,
        n_resamples=100,
        seed=42,
    )

    assert first["estimate"] == pytest.approx(
        data["severe"].mean()
    )

    np.testing.assert_allclose(
        first["bootstrap_distribution"],
        second["bootstrap_distribution"],
    )

    assert first["ci_lower"] <= first["estimate"]
    assert first["ci_upper"] >= first["estimate"]


def test_collision_bootstrap_requires_cluster_column():
    data = make_clustered_data().drop(
        columns="collision_id"
    )

    with pytest.raises(KeyError):
        collision_bootstrap(
            data=data,
            statistic=lambda frame: frame["severe"].mean(),
            n_resamples=10,
        )


def test_cramers_v_is_bounded():
    x = ["A", "A", "B", "B", "C", "C"]
    y = ["X", "Y", "X", "Y", "X", "Y"]

    result = bias_corrected_cramers_v(x, y)

    assert 0 <= result <= 1


def test_cramers_v_detects_strong_association():
    x = ["A"] * 50 + ["B"] * 50
    y = ["X"] * 50 + ["Y"] * 50

    result = bias_corrected_cramers_v(x, y)

    assert result > 0.9


def test_cramers_v_returns_zero_for_constant_input():
    x = ["A", "A", "A", "A"]
    y = ["X", "Y", "X", "Y"]

    result = bias_corrected_cramers_v(x, y)

    assert result == 0.0


def test_benjamini_hochberg_returns_valid_results():
    p_values = [0.001, 0.01, 0.04, 0.20, 0.80]

    result = benjamini_hochberg(
        p_values,
        q=0.05,
    )

    assert len(result) == len(p_values)
    assert result["p_value_adjusted"].between(0, 1).all()
    assert result["reject_fdr"].dtype == bool
    assert (
        result["p_value_adjusted"]
        >= result["p_value"]
    ).all()


def test_benjamini_hochberg_rejects_invalid_values():
    with pytest.raises(ValueError):
        benjamini_hochberg(
            [0.01, 1.5],
            q=0.05,
        )


def test_logistic_gee_returns_positive_effect():
    rng = np.random.default_rng(42)

    collision_id = np.repeat(
        np.arange(100),
        2,
    )

    predictor = rng.normal(
        size=len(collision_id)
    )

    probability = 1 / (
        1 + np.exp(-(-0.3 + 1.2 * predictor))
    )

    severe = rng.binomial(
        1,
        probability,
    )

    data = pd.DataFrame(
        {
            "collision_id": collision_id,
            "severe": severe,
            "predictor": predictor,
        }
    )

    result = fit_logistic_gee(
        data=data,
        formula="severe ~ predictor",
        group_col="collision_id",
    )

    assert "predictor" in result.params.index
    assert result.params["predictor"] > 0
    assert np.isfinite(result.params["predictor"])
    assert np.isfinite(result.bse["predictor"])