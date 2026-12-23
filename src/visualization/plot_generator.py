import argparse
import base64
import json
import math
import re
import warnings
from collections.abc import Iterator
from contextlib import nullcontext
from io import BytesIO
from pathlib import Path

import matplotlib as mpl
import numpy as np
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages
from openpyxl import load_workbook

from src.algorithms.constructive.nn import nearest_neighbor
from src.algorithms.improvements.improvement_1 import project_cities, remove_crossings
from src.problems.tsp import TSPProblem
from src.runner.experiment_runner import best_permutation_column, is_valid_permutation
from src.visualization import charts, classic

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


def load_csv(path: Path) -> pd.DataFrame:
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
            city = "losowe" if start == "None" else str(int(start) + 1)
            if start == "None" and not {"base_seed", "runs"}.issubset(conditions):
                continue
            if len(subset) == 2 and subset["algorithm"].nunique() == 2:
                yield instance, "nn", "algorithm", "algorithm", [
                    f"Miasto startowe   {city}",
                    *(f"{k}={subset[k].iloc[0]}" for k in conditions),
                ], subset


def load_lab2(path: Path) -> pd.DataFrame:
    raw = path.read_bytes()
    text = raw.decode(
        "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    )
    rows = []
    instance = None
    for line in text.splitlines():
        if match := re.fullmatch(r"=== Instance (\d+) ===", line):
            instance = "TSP_" + match[1]
        elif " -> min:" in line:
            match = re.fullmatch(
                r"(IHC|SA|TS) \((.+), (.+)\) -> min: ([\d.]+), mean: ([\d.]+), time: ([\d.]+)s",
                line,
            )
            if not match or instance is None:
                raise ValueError(f"Unknown Lab 2 result: {line}")
            alg, a, b, minimum, mean, time = match.groups()
            mode, setting = (b, a) if alg == "IHC" else (a, b)
            key, val = setting.split("=")
            if key == "tabu":
                key = "tabu_length"
            rows.append(
                dict(
                    instance=instance,
                    algorithm=alg.lower(),
                    param_mode=mode,
                    parameters=f"mode={mode}, {key}={val}",
                    min=float(minimum),
                    mean=float(mean),
                    std=np.nan,
                    mean_time_s=float(time),
                    **{f"param_{key}": val},
                )
            )
    if not rows:
        raise ValueError("No Lab 2 results found")
    return pd.DataFrame(rows)


def load_results(path: Path) -> pd.DataFrame:
    df = load_lab2(path) if path.suffix == ".txt" else load_csv(path)
    cols = ["min", "mean", "mean_time_s"]
    if path.suffix != ".txt":
        cols.append("std")
    if (
        df.empty
        or not np.isfinite(df[cols].to_numpy(dtype=float)).all()
        or (df[cols] < 0).any().any()
        or (df["mean"] + 0.000051 < df["min"]).any()
    ):
        raise ValueError("Invalid experiment statistics")
    # Lab 3 keeps an exact minimum but rounds the mean to four decimals.
    df["mean"] = df["mean"].clip(lower=df["min"])
    if "geometric_nn" in df.algorithm.values:
        # A missing start parameter defaults to city 1 in both NN handlers.
        if "param_start" not in df:
            df["param_start"] = pd.Series(index=df.index, dtype="string")
        df["param_start"] = df.param_start.astype("string")
        mask = df.algorithm.isin(["nn", "geometric_nn"]) & df.param_start.isna()
        df.loc[mask, "param_start"] = "0"
    return df


def route_pages(path, instance, group, panel):
    if not instance.startswith("TSP_") or path.suffix != ".csv":
        return
    local = path.with_name(path.stem + "_best.csv")
    saved = path.parent.parent / "best_permutations" / f"{instance.lower()}_best.csv"
    file = local if local.exists() else saved
    if not file.exists():
        return
    n = int(instance.split("_")[1])
    matrix_file = next((ROOT / "data/tsp").glob(f"*_{n}.xlsx"), None)
    if not matrix_file:
        return
    problem = TSPProblem(matrix_file)
    routes = pd.read_csv(file, encoding="utf-8-sig", sep=None, engine="python")
    if routes["position"].tolist() != list(range(1, n + 1)):
        raise ValueError(f"Incorrect route positions: {file}")
    records = {}
    for _, row in charts.ranking(group).iterrows():
        name = row.method
        if name not in routes:
            continue
        tour = (routes[name] - 1).tolist()
        if not is_valid_permutation(tour, n):
            raise ValueError(f"Invalid permutation: {file} / {name}")
        tour = list(map(int, tour))
        cost = problem.evaluate(tour)
        if not math.isclose(cost, row["min"], rel_tol=0, abs_tol=0.000051):
            warnings.warn(f"Skipping {name}: {file} does not match {path}")
            continue
        records[name] = (name, cost, tour)
    if len(records) < 2:
        return
    points = project_cities(problem.distance_matrix)[:, ::-1]
    # The sign of an eigenvector can vary between LAPACK implementations.
    for axis in points.T:
        if axis[np.argmax(abs(axis))] < 0:
            axis *= -1
    panel["xy"] = points.tolist()
    for name, cost, tour in records.values():
        panel["routes"][name] = dict(
            tour=[i + 1 for i in tour],
            cost=cost,
            back=float(problem.distance_matrix[tour[-1], tour[0]]),
        )
    pairs = []
    if "nn" in records:
        pairs.append(("nn", next(m for m in records if m != "nn")))
        if "geometric_nn" in records and ("nn", "geometric_nn") not in pairs:
            pairs.append(("nn", "geometric_nn"))
    if {"ihc_baseline", "partial_ihc"} <= records.keys():
        pairs.append(("ihc_baseline", "partial_ihc"))
    if not pairs:
        a, b = list(records)[:2]
        pairs.append((b, a))
    for a, b in pairs:
        yield f"{instance}_{a}_{b}", charts.routes(
            instance, points, [records[a], records[b]], problem.distance_matrix
        )


def parameter_pages(df, parameter, solvers):
    for instance, name, param, key, fixed, subset in parameter_groups(df, parameter):
        numbers = pd.to_numeric(subset[key], errors="coerce")
        if numbers.notna().all():
            subset = subset.loc[numbers.sort_values().index]
        for offset in range(0, len(subset), 9):
            part = subset.iloc[offset : offset + 9]
            yield f"{instance}_{name}_{param}", charts.comparison(
                instance, part, solvers.get(instance), key, fixed, scale=subset
            )


def interactive_panel(g, solver):
    rows = g.rename(columns={"mean_time_s": "time", "base_seed": "seed"}).copy()
    if solver:
        rows["gap"] = 100 * (rows["min"] - solver) / solver
    if "runs" in rows:
        rows.loc[rows.runs == 1, "std"] = np.nan
    keys = [
        "method",
        "parameters",
        "min",
        "mean",
        "max",
        "std",
        "time",
        "gap",
        "runs",
        "seed",
    ]
    values = rows[[k for k in keys if k in rows]].to_json(orient="records")
    return dict(rows=json.loads(values), solver=solver, routes={})


def write_html(path, source, panels, methods):
    template = Path(__file__).with_name("report.html").read_text(encoding="utf-8")
    colors = [
        "#ffbf7e",
        "#69c3ff",
        "#55eed0",
        "#c1a8ff",
        "#ff8baf",
        "#f3ea80",
        "#a1db85",
        "#f4a8f4",
    ]
    # Only numbers and palette constants enter SVG markup. Text labels use textContent.
    legend = {
        m: [charts.method(m)[0], colors[i % len(colors)]] for i, m in enumerate(methods)
    }
    data = json.dumps(
        dict(source=source, instances=panels, methods=legend), allow_nan=False
    ).replace("<", r"\u003c")
    path.write_text(template.replace("REPORT_DATA_PLACEHOLDER", data), encoding="utf-8")


def with_methods(df):
    df = df.copy()
    df["method"] = [
        best_permutation_column(a, {"keep_ratio": r}) if a == "partial_ihc" else a
        for a, r in zip(df.algorithm, df.get("param_keep_ratio", [None] * len(df)))
    ]
    return df


def report_pages(path, df, solvers, panels):
    groups = sorted(df.groupby("instance"), key=lambda p: int(p[0].split("_")[-1]))
    if len(groups) > 1 and len(groups) <= 4 and df.method.nunique() <= 9:
        yield "porownanie", charts.overview(groups, solvers)
    for instance, g in groups:
        solver = solvers.get(instance)
        panels[instance] = interactive_panel(g, solver)
        yield from route_pages(path, instance, g, panels[instance])
        rows = charts.ranking(g)
        if len(rows) > 1 or len(g) == 1:
            for offset in range(0, len(rows), 9):
                yield f"{instance}_ranking", charts.comparison(
                    instance, rows.iloc[offset : offset + 9], solver, scale=rows
                )
        if len(g) > 1 and len(rows) <= 9:
            yield f"{instance}_czas", charts.tradeoff(instance, g, solver)
        if "param_keep_ratio" in g and g.algorithm.nunique() > 1:
            yield from parameter_pages(g, "keep_ratio", solvers)
        if "param_start" in g:
            yield from parameter_pages(g, "algorithm", solvers)
        if g.algorithm.nunique() == 1 and len(g) > 1:
            yield from parameter_pages(g, None, solvers)


def start_pages(path):
    with pd.ExcelFile(path) as book:
        for sheet in book.sheet_names:
            if re.fullmatch(r"NN_\d+", sheet):
                values = pd.read_excel(book, sheet_name=sheet, index_col="Start")[
                    "Długość trasy NN"
                ]
                instance = sheet.replace("NN_", "TSP_")
                yield instance + "_start", charts.starts(instance, values)


def matching_nn_routes(instance, rows, panel):
    # The runner stores only one global best per method. Its NN start may differ
    # from the start in this controlled comparison, even within the same CSV.
    if not instance.startswith("TSP_") or rows.param_start.iloc[0] == "None":
        return
    start = int(rows.param_start.iloc[0])
    pair = rows.set_index("algorithm")
    names = ("nn", "geometric_nn")
    if all(
        name in panel["routes"]
        and panel["routes"][name]["tour"][0] == start + 1
        and abs(panel["routes"][name]["cost"] - pair.loc[name, "min"]) <= 0.000051
        for name in names
    ):
        yield from classic.correction(instance, panel)
        return
    n = int(instance.split("_")[-1])
    path = next((ROOT / "data/tsp").glob(f"*_{n}.xlsx"), None)
    if path is None or not 0 <= start < n:
        return
    problem = TSPProblem(path)
    try:
        xy = project_cities(problem.distance_matrix)
        tour = nearest_neighbor(problem.distance_matrix, start=start)
        corrected = remove_crossings(tour, xy)
    except ValueError as exc:
        warnings.warn(f"Skipping NN projection: {exc}")
        return
    reconstructed = dict(xy=xy[:, ::-1], routes={})
    for name, cycle in zip(names, (tour, corrected)):
        cost = problem.evaluate(cycle)
        if abs(cost - pair.loc[name, "min"]) > 0.000051:
            warnings.warn(f"Skipping NN projection: {name} differs from CSV")
            return
        reconstructed["routes"][name] = dict(tour=[i + 1 for i in cycle], cost=cost)
    yield from classic.correction(instance, reconstructed, reconstructed=True)


def standalone_pages(df, solvers, panels, parameter=None, all_parameters=False):
    for instance, group in sorted(
        df.groupby("instance"), key=lambda item: int(item[0].split("_")[-1])
    ):
        solver = solvers.get(instance)
        panel = panels.get(instance, {"routes": {}})
        if not parameter and not all_parameters:
            ranking = charts.ranking(group)
            if len(ranking) > 1 or len(group) == 1:
                for start in range(0, len(ranking), 9):
                    yield from classic.series_pages(
                        instance, ranking.iloc[start : start + 9], solver
                    )
        for _, name, param, key, fixed, rows in parameter_groups(group, parameter):
            if not (
                all_parameters
                or parameter
                or group.algorithm.nunique() == 1
                or param in ("keep_ratio", "algorithm")
            ):
                continue
            if param == "algorithm":
                yield from matching_nn_routes(instance, rows, panel)
            if (
                param == "keep_ratio"
                and name == "partial_ihc"
                and {
                    "param_mode",
                    "param_strategy",
                    "param_move_budget",
                    "runs",
                    "base_seed",
                }.issubset(rows.columns)
            ):
                yield from classic.restart_effect(instance, rows, fixed)
            numbers = pd.to_numeric(rows[key], errors="coerce")
            if numbers.notna().all():
                rows = rows.loc[numbers.sort_values().index]
            for start in range(0, len(rows), 9):
                part = rows.iloc[start : start + 9]
                yield from classic.series_pages(instance, part, solver, key, fixed)


def save_pages(pages, folder, pdf_path=None, panels=None):
    count = 0
    pdf = PdfPages(pdf_path) if pdf_path else nullcontext()
    with pdf as document:
        for count, (stem, fig) in enumerate(pages, 1):
            folder.mkdir(parents=True, exist_ok=True)
            stem = re.sub(r"[^a-zA-Z0-9_-]", "_", stem)
            fig.savefig(folder / f"{stem}_{count:03d}.png", dpi=150)
            if document:
                document.savefig(fig)
            if panels:
                instance = "_".join(stem.split("_")[:2])
                if instance in panels:
                    buffer = BytesIO()
                    fig.savefig(buffer, format="png", dpi=88)
                    panels[instance].setdefault("plots", []).append(
                        {
                            "title": fig.texts[2].get_text(),
                            "section": fig.texts[0]
                            .get_text()
                            .removeprefix("IO    /    ")
                            .replace("   /   ", " · "),
                            "image": base64.b64encode(buffer.getvalue()).decode(
                                "ascii"
                            ),
                        }
                    )
            fig.clear()
    return count


def generate_plots(
    input_path: Path,
    output_dir: Path,
    algorithm: str | None = None,
    parameter: str | None = None,
    solver_path: Path = SOLVER_FILE,
    report: bool = False,
    classic_only: bool = False,
) -> int:
    panels = {}
    if input_path.suffix == ".xlsx":
        if parameter or algorithm:
            raise ValueError("Lab 1 expects no filters")
        pages = start_pages(input_path)
    else:
        df = load_results(input_path)
        if algorithm:
            df = df[df.algorithm == algorithm]
        solvers = load_solver_results(solver_path) if solver_path.is_file() else {}
        df = with_methods(df)
        if classic_only:
            pages = standalone_pages(
                df, solvers, panels, parameter, all_parameters=True
            )
        elif report and not parameter:
            pages = report_pages(input_path, df, solvers, panels)
        else:
            pages = parameter_pages(df, parameter, solvers)
    output_dir.mkdir(parents=True, exist_ok=True)
    with mpl.rc_context({"pdf.fonttype": 42, "font.family": "DejaVu Sans"}):
        count = save_pages(
            pages, output_dir, output_dir / "raport.pdf" if report else None
        )
        if report and not classic_only and input_path.suffix != ".xlsx":
            extra = standalone_pages(df, solvers, panels, parameter)
            count += save_pages(
                extra, output_dir / "wykresy", output_dir / "wykresy.pdf", panels
            )
            if panels:
                write_html(
                    output_dir / "raport.html",
                    input_path.name,
                    panels,
                    df.method.unique(),
                )
        return count


def result_files(root):
    # The combined CSV already includes the individual instances.
    raw = root / "raw_csv"
    for path in sorted(raw.glob("*.csv")):
        if path.stem.endswith("_best"):
            continue
        combined = raw / (path.stem.split("_")[0] + "_all_results.csv")
        if path == combined or not combined.exists():
            yield path
    for path in sorted((root / "lab3").glob("*.csv")):
        if re.fullmatch(r"[a-zA-Z0-9]+_tsp_\d+", path.stem):
            yield path


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input", type=Path, default=RESULTS / "raw_csv" / "tsp_all_results.csv"
    )
    parser.add_argument("--output", type=Path)
    parser.add_argument("--algorithm")
    parser.add_argument(
        "--report",
        action="store_true",
        help="Podsumowanie w PDF i PNG oraz interaktywny HTML dla CSV i TXT bez --parameter",
    )
    parser.add_argument("--parameter")
    parser.add_argument("--solver-file", type=Path, default=SOLVER_FILE)
    parser.add_argument(
        "--classic",
        action="store_true",
        help="Osobne PNG dla każdego porównania parametrów",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Raporty dla wyników projektu i Lab 3, każdy w osobnym katalogu",
    )
    args = parser.parse_args()
    if args.all:
        if args.algorithm or args.parameter:
            parser.error("--all nie przyjmuje filtrów")
        root = args.output or RESULTS / "plots"
        files = list(result_files(RESULTS))
        if not files:
            parser.error("Brak wyników w results/raw_csv i results/lab3")
        for path in files:
            dest = root / path.stem / "raport"
            count = generate_plots(
                path, dest, solver_path=args.solver_file, report=True
            )
            if args.classic:
                count += generate_plots(
                    path,
                    dest / "parametry",
                    solver_path=args.solver_file,
                    classic_only=True,
                )
            print(f"Liczba wykresów: {count}  |  {dest}")
        raise SystemExit(0)
    folder = args.output or RESULTS / "plots" / args.input.stem
    if (args.report or args.classic) and not args.output:
        suffix = "_".join(
            v
            for v in (
                "klasyczne" if args.classic else "raport",
                args.algorithm,
                args.parameter,
            )
            if v
        )
        folder /= re.sub(r"[^a-zA-Z0-9_-]", "_", suffix)
    count = generate_plots(
        args.input,
        folder,
        args.algorithm,
        args.parameter,
        args.solver_file,
        args.report,
        args.classic,
    )
    if count == 0:
        parser.error(
            "Brak porównywalnych konfiguracji dla wybranych danych i parametrów"
        )
    print(f"Liczba wykresów: {count}  |  {folder}")
