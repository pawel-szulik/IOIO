from pathlib import Path

import numpy as np
import pandas as pd

from src.problems.base_problem import BaseProblem


class TSPProblem(BaseProblem):
    def __init__(self, filepath: str | Path) -> None:
        self.distance_matrix = self._load_distance_matrix(filepath)
        self.n = int(self.distance_matrix.shape[0])

    @staticmethod
    def _load_distance_matrix(filepath: str | Path) -> np.ndarray:
        df = pd.read_excel(filepath, sheet_name=0, index_col=0)
        df = df.dropna(how="all").dropna(axis=1, how="all")

        if df.empty or df.shape[0] != df.shape[1]:
            raise ValueError(
                f"Distance matrix in {filepath} must be non-empty and square, got {df.shape}"
            )

        if list(df.index) != list(df.columns):
            raise ValueError(f"Row and column labels do not align in {filepath}")

        matrix = df.to_numpy(dtype=float)
        np.fill_diagonal(matrix, 0.0)

        nan_count = int(np.isnan(matrix).sum())
        if nan_count > 0:
            raise ValueError(
                f"Distance matrix in {filepath} contains {nan_count} missing off-diagonal entries"
            )

        if not np.isfinite(matrix).all() or (matrix < 0.0).any():
            raise ValueError(
                f"Distance matrix in {filepath} contains negative or non-finite values"
            )

        if not np.allclose(matrix, matrix.T, rtol=1e-9, atol=1e-9):
            raise ValueError(f"Distance matrix in {filepath} is not symmetric")

        return matrix

    def evaluate(self, permutation: list[int]) -> float:
        if len(permutation) != self.n:
            raise ValueError(
                f"Expected permutation of length {self.n}, got {len(permutation)}"
            )
        idx = np.asarray(permutation, dtype=np.intp)
        return float(self.distance_matrix[idx, np.roll(idx, -1)].sum())
