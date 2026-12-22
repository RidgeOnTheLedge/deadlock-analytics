from typing import Literal

import pandas as pd
from scipy.stats import mannwhitneyu

Alternative = Literal["two-sided", "greater", "less"]
Method = Literal["auto", "asymptotic", "exact"]

def effect_size(U, pop1, pop2):
    return U  / (pop1 * pop2)

def run_mann_whitney(
    df1: pd.DataFrame,
    df2: pd.DataFrame,
    column: str,
    alternative: Alternative = "two-sided",
    method: Method = "auto",
) -> tuple[float, float, int, int, float]:
    """
    :param df1: DataFrame from population 1
    :param df2: DataFrame from population 2
    :param column: Column to be compared between pop 1 and pop 2
    :param alternative:
    :param method:

    :return: statistic = Mann-Whitney U statistic corresponding with sample x.
             pvalue = The associated p-value for the chosen alternative
    """
    if column not in df1.columns or column not in df2.columns:
        raise KeyError(f"Column '{column}' must exist in both DataFrames.")

    pop1 = df1[column].dropna()
    pop2 = df2[column].dropna()

    pop1_size = len(pop1)
    pop2_size = len(pop2)

    result = mannwhitneyu(pop1, pop2, alternative=alternative, method=method)

    effect = effect_size(result.statistic, pop1_size, pop2_size)

    return float(result.statistic), float(result.pvalue), int(pop1_size), int(pop2_size), float(effect)
