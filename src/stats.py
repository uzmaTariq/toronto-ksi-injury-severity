"""Statistical helpers for Phase 3 EDA.

All resampling and inferential methods account for the person records
being clustered within collisions.
"""

from collections.abc import Callable, Iterable

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy.stats import chi2_contingency
from statsmodels.stats.multitest import multipletests


def collision_bootstrap(
    data: pd.DataFrame,
    statistic: Callable[[pd.DataFrame], float],
    cluster_col: str = "collision_id",
    n_resamples: int = 2000,
    seed: int = 42,
    confidence_level: float = 0.95,
) -> dict:
    """Estimate a statistic with a collision-level bootstrap.

    Whole collisions are sampled with replacement. Every person record
    belonging to a sampled collision is included in that bootstrap
    sample.

    Parameters
    ----------
    data
        Person-level analysis data.
    statistic
        Function accepting a DataFrame and returning one numeric value.
    cluster_col
        Collision grouping column.
    n_resamples
        Number of bootstrap resamples.
    seed
        Random seed.
    confidence_level
        Percentile confidence-interval coverage.

    Returns
    -------
    dict
        Point estimate, confidence bounds, and bootstrap distribution.
    """
    if cluster_col not in data.columns:
        raise KeyError(f"Missing cluster column: {cluster_col}")

    if n_resamples <= 0:
        raise ValueError("n_resamples must be positive")

    if not 0 < confidence_level < 1:
        raise ValueError(
            "confidence_level must be between 0 and 1"
        )

    clusters = data[cluster_col].dropna().unique()

    if len(clusters) == 0:
        raise ValueError("No non-missing collision groups found")

    grouped = {
        cluster: group.copy()
        for cluster, group in data.groupby(
            cluster_col,
            sort=False,
        )
    }

    rng = np.random.default_rng(seed)
    bootstrap_values = np.empty(
        n_resamples,
        dtype=float,
    )

    for index in range(n_resamples):
        sampled_clusters = rng.choice(
            clusters,
            size=len(clusters),
            replace=True,
        )

        sampled_frames = [
            grouped[cluster]
            for cluster in sampled_clusters
        ]

        bootstrap_sample = pd.concat(
            sampled_frames,
            ignore_index=True,
        )

        bootstrap_values[index] = float(
            statistic(bootstrap_sample)
        )

    alpha = 1 - confidence_level

    lower, upper = np.quantile(
        bootstrap_values,
        [alpha / 2, 1 - alpha / 2],
    )

    return {
        "estimate": float(statistic(data)),
        "ci_lower": float(lower),
        "ci_upper": float(upper),
        "confidence_level": confidence_level,
        "n_resamples": n_resamples,
        "seed": seed,
        "bootstrap_distribution": bootstrap_values,
    }


def bias_corrected_cramers_v(
    x: Iterable,
    y: Iterable,
) -> float:
    """Calculate bias-corrected Cramér's V."""
    paired = pd.DataFrame(
        {
            "x": pd.Series(x),
            "y": pd.Series(y),
        }
    ).dropna()

    if paired.empty:
        return np.nan

    contingency = pd.crosstab(
        paired["x"],
        paired["y"],
    )

    rows, columns = contingency.shape

    if rows < 2 or columns < 2:
        return 0.0

    n = contingency.to_numpy().sum()

    if n <= 1:
        return 0.0

    chi_squared = chi2_contingency(
        contingency,
        correction=False,
    )[0]

    phi_squared = chi_squared / n

    corrected_phi_squared = max(
        0.0,
        phi_squared
        - ((columns - 1) * (rows - 1)) / (n - 1),
    )

    corrected_rows = rows - ((rows - 1) ** 2) / (n - 1)
    corrected_columns = (
        columns - ((columns - 1) ** 2) / (n - 1)
    )

    denominator = min(
        corrected_columns - 1,
        corrected_rows - 1,
    )

    if denominator <= 0:
        return 0.0

    return float(
        np.sqrt(corrected_phi_squared / denominator)
    )


def fit_logistic_gee(
    data: pd.DataFrame,
    formula: str,
    group_col: str = "collision_id",
):
    """Fit logistic GEE with exchangeable correlation.

    The returned model uses a binomial family, collision grouping,
    exchangeable working correlation, and robust standard errors.
    """
    if group_col not in data.columns:
        raise KeyError(f"Missing group column: {group_col}")

    required_data = data.dropna(
        subset=[group_col]
    ).copy()

    if required_data.empty:
        raise ValueError("No analyzable records remain")

    model = smf.gee(
        formula=formula,
        groups=required_data[group_col],
        data=required_data,
        family=sm.families.Binomial(),
        cov_struct=sm.cov_struct.Exchangeable(),
    )

    return model.fit(cov_type="robust")


def benjamini_hochberg(
    p_values: Iterable[float],
    q: float = 0.05,
) -> pd.DataFrame:
    """Apply Benjamini-Hochberg FDR correction."""
    p_values = np.asarray(
        list(p_values),
        dtype=float,
    )

    if p_values.size == 0:
        raise ValueError("At least one p-value is required")

    if np.isnan(p_values).any():
        raise ValueError("p-values cannot contain NaN")

    if ((p_values < 0) | (p_values > 1)).any():
        raise ValueError("p-values must be between 0 and 1")

    if not 0 < q < 1:
        raise ValueError("q must be between 0 and 1")

    rejected, adjusted, _, _ = multipletests(
        p_values,
        alpha=q,
        method="fdr_bh",
    )

    return pd.DataFrame(
        {
            "test_index": np.arange(len(p_values)),
            "p_value": p_values,
            "p_value_adjusted": adjusted,
            "reject_fdr": rejected,
            "fdr_q": q,
        }
    )