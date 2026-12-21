import argparse
import math
import re
from collections.abc import Iterator
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import ScalarFormatter
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "results"
SOLVER_FILE = ROOT / "deliverables" / "excel_templates" / "Najlepsze wyniki.xlsx"


def load_solver_results(path: Path) -> dict[str, float]:
    workbook = load_workbook(path, read_only=True, data_only=True)
    results = {}
    try:
        for sheet in workbook:
            if sheet["F2"].value != "Solver":
                continue
            value = sheet["F3"].value
            if isinstance(value, (int, float)) and math.isfinite(value) and value > 0:
                results[sheet.title.replace(" ", "_")] = float(value)
    finally:
        workbook.close()
    return results


def load_results(path: Path) -> pd.DataFrame:
    with path.open(encoding="utf-8-sig") as file:
        lab = file.readline().startswith("instancja;")

    if lab:
        df = pd.read_csv(path, sep=";", decimal=",", encoding="utf-8-sig")
        df = df.rename(
            columns={
                "instancja": "instance",
                "algorytm": "algorithm",
                "średnia": "mean",
                "odch. std": "std",
                "czas": "mean_time_s",
            }
        )
        df["instance"] = "TSP_" + df["instance"].astype(str)
        # B1 repeats the same baseline under different parameter labels.
        df = df.drop(columns=["parametr", "wartość"], errors="ignore")
    else:
        df = pd.read_csv(path, encoding="utf-8-sig")

    required = {
        "instance",
        "algorithm",
        "parameters",
        "min",
        "mean",
        "std",
        "mean_time_s",
    }
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    # Both runners store the full parameter set, including None and lists.
    def parse_parameters(text: str) -> dict[str, str]:
        pairs = re.split(r",\s*(?=\w+=)", text)
        return dict(pair.split("=", 1) for pair in pairs if "=" in pair)

    params = pd.DataFrame(df["parameters"].fillna("").map(parse_parameters).tolist())
    for key in params:
        df[f"param_{key}"] = params[key]

    return df.drop_duplicates()


def selection_label(row: pd.Series) -> str:
    name = row["param_selection"]
    options = {
        "tournament": ("param_tournament_size", "3"),
        "rank": ("param_s", "1.7"),
        "roulette": ("param_roulette_method", "inverse"),
    }
    if name not in options:
        return str(name)
    key, default = options[name]
    value = row.get(key)
    value = default if pd.isna(value) else value
    if name == "tournament":
        return f"Turniej (k={value})"
    if name == "rank":
        return f"Ranking (s={value})"
    return "Ruletka (1/f)" if value == "inverse" else "Ruletka (Δf + ε)"


def parameter_groups(
    df: pd.DataFrame,
    parameter: str | None = None,
) -> Iterator[tuple[str, str, str, str, list[str], pd.DataFrame]]:
    for (instance, algorithm), group in df.groupby(["instance", "algorithm"]):
        keys = [
            key
            for key in group
            if key.startswith("param_") and group[key].notna().any()
        ]
        for key in keys:
            name = key.removeprefix("param_")
            if parameter and name != parameter:
                continue
            fixed = [k for k in keys if k != key]
            fixed.extend(k for k in ("runs", "base_seed") if k in group)
            data = group.dropna(subset=[key])
            if key == "param_selection":
                if data[key].nunique() < 2:
                    continue
                settings = {"param_tournament_size", "param_s", "param_roulette_method"}
                fixed = [k for k in fixed if k not in settings]
                data = data.copy()
                data[key] = data.apply(selection_label, axis=1)
            subsets = (
                data.groupby(fixed, dropna=False, sort=False) if fixed else [((), data)]
            )
            for _, subset in subsets:
                if subset[key].nunique() < 2:
                    continue
                constants = [
                    f"{k.removeprefix('param_')}={subset[k].iloc[0]}"
                    for k in fixed
                    if pd.notna(subset[k].iloc[0])
                ]
                yield instance, algorithm, name, key, constants, subset

    # Compare NN with its geometric variant for an identical starting city.
    if parameter in (None, "algorithm") and "param_start" in df:
        pairs = df[df["algorithm"].isin(["nn", "geometric_nn"])]
        conditions = [k for k in ("runs", "base_seed") if k in pairs]
        for group_key, subset in pairs.groupby(
            ["instance", "param_start", *conditions]
        ):
            instance, start = group_key[:2]
            if len(subset) == 2 and subset["algorithm"].nunique() == 2:
                yield instance, "nn", "algorithm", "algorithm", [
                    f"start={start}"
                ], subset


def plot_results(
    data: pd.DataFrame,
    key: str,
    title: str,
    constants: list[str],
    solver: float | None,
    output: Path,
) -> None:
    labels = data[key].astype(str)
    numeric = pd.to_numeric(labels, errors="coerce")
    if numeric.notna().all():
        data = data.loc[numeric.sort_values().index]
        labels = labels.loc[data.index]

    if key == "algorithm":
        labels = labels.replace({"nn": "NN", "geometric_nn": "NN po korekcie"})
    elif key == "param_selection":
        labels = labels.str.replace(" (", "\n(", regex=False)

    x = list(range(len(data)))
    fig, axes = plt.subplots(2, 2, figsize=(max(11, len(x) * 1.65), 7.5))
    fig.suptitle(title, fontsize=15, fontweight="bold")
    fig.text(0.5, 0.92, "   ".join(constants), ha="center", fontsize=9)

    cost, deviation, time, gap = axes.flat
    line = "-" if numeric.notna().all() else ""
    cost.plot(x, data["min"], "o" + line, label="Minimum", color="#006C67")
    cost.plot(
        x,
        data["mean"],
        "s" + line * 2,
        label="Średnia",
        color="#3455A4",
        fillstyle="none",
        markersize=9,
    )
    cost.set_title("Długość trasy" if title.startswith("TSP") else "Czas zakończenia")
    deviation.bar(x, data["std"], color="#3455A4", width=0.55)
    deviation.set_title("Odchylenie standardowe")
    if (data["std"] == 0).all():
        deviation.set_ylim(0, 1)
        deviation.set_yticks([0])
        note = (
            "Jeden przebieg na wariant"
            if "runs" in data and (data["runs"] == 1).all()
            else "Odchylenie równe 0"
        )
        deviation.text(0.5, 0.5, note, ha="center", transform=deviation.transAxes)
    time.bar(x, data["mean_time_s"], color="#006C67", width=0.55)
    time.set_title("Średni czas obliczeń [s]")

    if solver is not None:
        cost.axhline(solver, color="#A45211", linestyle=":", label="Solver")
        values = 100 * (data["min"] - solver) / solver
        gap.bar(
            x,
            values,
            color=["#006C67" if v <= 0 else "#BA5A24" for v in values],
            width=0.55,
        )
        gap.axhline(0, color="#424C58", linewidth=0.8)
        gap.set_title(f"Odchylenie minimum od Solvera [%]  (Solver = {solver})")
    else:
        gap.set_axis_off()
        gap.text(0.5, 0.5, "Brak wyniku Solvera", ha="center", transform=gap.transAxes)

    cost.legend(fontsize=8, loc="best")
    rotation = 30 if labels.str.len().max() > 7 and key != "param_selection" else 0
    for ax in axes.flat:
        if ax.axison:
            ax.set_xlim(-0.5, len(x) - 0.5)
            ax.set_xticks(x, labels, rotation=rotation, fontsize=9)
            ax.yaxis.set_major_formatter(ScalarFormatter(useOffset=False))
            ax.grid(axis="y", alpha=0.2)
            ax.set_axisbelow(True)
            ax.spines[["top", "right"]].set_visible(False)

    fig.tight_layout(rect=(0, 0, 1, 0.91), h_pad=2)
    fig.savefig(output, dpi=160, bbox_inches="tight")
    plt.close(fig)


def generate_plots(
    input_path: Path,
    output_dir: Path,
    algorithm: str | None = None,
    parameter: str | None = None,
    solver_path: Path = SOLVER_FILE,
) -> int:
    df = load_results(input_path)
    if algorithm:
        df = df[df["algorithm"] == algorithm]

    solvers = load_solver_results(solver_path) if solver_path.is_file() else {}
    output_dir.mkdir(parents=True, exist_ok=True)
    count = 0
    for instance, name, param, key, fixed, subset in parameter_groups(df, parameter):
        count += 1
        stem = re.sub(r"[^a-zA-Z0-9_-]", "_", f"{instance}_{name}_{param}")
        path = output_dir / f"{stem}_{count:03d}.png"
        title = f"{instance.replace('_', ' ')}   |   {name.upper()}   |   {param}"
        if key == "algorithm":
            title = f"{instance.replace('_', ' ')}   |   NN przed usunięciem przecięć i po korekcie"
        plot_results(subset, key, title, fixed, solvers.get(instance), path)

    return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input", type=Path, default=RESULTS / "raw_csv" / "tsp_all_results.csv"
    )
    parser.add_argument("--output", type=Path)
    parser.add_argument("--algorithm")
    parser.add_argument("--parameter")
    parser.add_argument("--solver-file", type=Path, default=SOLVER_FILE)
    args = parser.parse_args()
    folder = args.output or RESULTS / "plots" / args.input.stem
    count = generate_plots(
        args.input, folder, args.algorithm, args.parameter, args.solver_file
    )
    if count == 0:
        parser.error(
            "Brak porównywalnych konfiguracji dla wybranych danych i parametrów"
        )
    print(f"Zapisano {count} wykresów w {folder}")
