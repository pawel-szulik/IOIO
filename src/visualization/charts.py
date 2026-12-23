import math
import textwrap

import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.ticker import FuncFormatter, MaxNLocator

INK = "#12273E"
MUTED = "#49617A"
RULE = "#D5E0E7"
TEAL = "#00796C"
BLUE = "#315AC6"
ORANGE = "#B64B25"
PAPER = "#F8FAFC"
NIGHT = "#0A1B30"
MINT = "#57EDD1"
GOLD = "#FFC17F"
LIGHT = "#B2C7DD"

METHODS = {
    "nn": ("NN", "#D3582B", "o"),
    "geometric_nn": ("NN po korekcie", "#A63672", "P"),
    "ihc": ("IHC", BLUE, "s"),
    "sa": ("SA", TEAL, "D"),
    "ts": ("TS", "#8150BB", "^"),
    "ga": ("GA", "#AC3E62", "X"),
    "vns": ("VNS", "#237797", "v"),
    "ihc_baseline": ("IHC od zera", "#795633", "h"),
    "partial_ihc": ("IHC z pamięcią", "#126554", "p"),
}
PARAMETERS = {
    "algorithm": "NN przed korektą i po niej",
    "k": "Liczba wspinaczek",
    "mode": "Rodzaj ruchu",
    "strategy": "Strategia przeszukiwania",
    "iterations": "Liczba iteracji",
    "t0": "Temperatura początkowa",
    "t_min": "Temperatura końcowa",
    "alpha": "Współczynnik chłodzenia",
    "l_steps": "Liczba kroków w jednej temperaturze",
    "tabu_length": "Długość listy tabu",
    "sample_size": "Liczba badanych sąsiadów",
    "pm": "Prawdopodobieństwo mutacji",
    "pc": "Prawdopodobieństwo krzyżowania",
    "population_size": "Wielkość populacji",
    "generations": "Liczba pokoleń",
    "selection": "Dobór rodziców",
    "crossover": "Rodzaj krzyżowania",
    "tournament_size": "Rozmiar turnieju",
    "s": "Presja selekcji rankingowej",
    "elite_size": "Wielkość elity",
    "roulette_method": "Wagi w selekcji ruletkowej",
    "keep_ratio": "Udział połączeń chronionych przy restarcie",
    "move_budget": "Limit ocen sąsiadów",
    "start": "Miasto startowe",
    "shake_steps": "Liczba ruchów zaburzających",
}


def method(name: str) -> tuple[str, str, str]:
    return METHODS.get(name, (name.upper(), INK, "o"))


def number(value: float, digits: int = 2) -> str:
    s = f"{value:,.{digits}f}"
    if digits:
        s = s.rstrip("0").rstrip(".")
    return s.replace(",", " ").replace(".", ",").replace("-", "−")


def percent(value: float) -> str:
    if 0 < abs(value) < 0.005:
        return ("+" if value > 0 else "−") + "<0,01%"
    return ("+" if value > 0 else "") + number(value) + "%"


def duration(t: float) -> str:
    if 0 < t < 0.001:
        return number(t * 1e6, 1) + " µs"
    if 0 < t < 1:
        return number(t * 1e3, 2) + " ms"
    return number(t, 3) + " s"


def text(fig, x, y, label, size=12, color=INK, bold=False, align="left", mono=False):
    fig.text(
        x,
        y,
        label,
        color=color,
        fontsize=size,
        ha=align,
        va="center",
        family="DejaVu Sans Mono" if mono else "DejaVu Sans",
        weight="bold" if bold else "normal",
        parse_math=False,
    )


def line(fig, x1, y1, x2, y2, color=RULE, width=1, **kwargs):
    fig.add_artist(
        Line2D(
            [x1, x2],
            [y1, y2],
            transform=fig.transFigure,
            color=color,
            lw=width,
            solid_capstyle="round",
            **kwargs,
        )
    )


def dot(fig, x, y, color, size=8, marker="o", edge=None):
    line(
        fig,
        x,
        y,
        x,
        y,
        color,
        0,
        marker=marker,
        markersize=size,
        markeredgewidth=1.4,
        markeredgecolor=edge or color,
        markevery=[0],
    )


def rect(fig, x, y, w, h, color):
    fig.add_artist(
        Rectangle(
            (x, y),
            w,
            h,
            transform=fig.transFigure,
            facecolor=color,
            edgecolor="none",
            zorder=-1,
        )
    )


def page(section, instance, title, caption, footer, dark=False):
    fig = Figure(figsize=(16, 9), facecolor=NIGHT if dark else PAPER, dpi=100)
    ink, muted, rule, accent = (
        ("white", LIGHT, "#29435C", MINT) if dark else (INK, MUTED, RULE, TEAL)
    )
    for i, h in enumerate((0.015, 0.026, 0.037)):
        line(
            fig,
            0.048 + i * 0.007,
            0.939 - h / 2,
            0.048 + i * 0.007,
            0.939 + h / 2,
            accent,
            3.8,
        )
    text(
        fig, 0.078, 0.939, "IO    /    " + section.upper(), 11, accent, True, mono=True
    )
    text(fig, 0.953, 0.939, instance.replace("_", "  "), 13, ink, True, "right", True)
    text(fig, 0.045, 0.85, title, 28 if len(title) < 52 else 23, ink, True)
    text(fig, 0.047, 0.784, caption, 13, muted)
    line(fig, 0.047, 0.094, 0.953, 0.094, rule)
    text(fig, 0.047, 0.051, footer, 10.8, muted)
    return fig


def ranking(group: pd.DataFrame) -> pd.DataFrame:
    return group.sort_values(["min", "mean", "mean_time_s"]).drop_duplicates("method")


def overview(groups, solvers):
    names = list(dict.fromkeys(m for _, g in groups for m in g.method))
    ref = all(i in solvers for i, _ in groups)
    title = (
        "Najkrótsze trasy na tle Solvera" if ref else "Najlepsze wyniki według metody"
    )
    if not all(i.startswith("TSP") for i, _ in groups):
        title = "Najlepsze wyniki według metody"
    caption = (
        "Długość słupka pokazuje różnicę procentową względem Solvera. Krótsza trasa daje wynik ujemny."
        if ref and groups[0][0].startswith("TSP")
        else "Każda kolumna pokazuje minima dla jednej instancji. Im niższa wartość, tym lepiej."
    )
    if ref and not groups[0][0].startswith("TSP"):
        caption += "   •   Słupki pokazują różnicę względem Solvera."
    if not ref:
        caption += "   •   Słupki pokazują nadwyżkę nad minimum kolumny."
    fig = page(
        "Porównanie metod",
        f"{sum(len(g) for _,g in groups)} KONFIGURACJI",
        title,
        caption,
        "Wyróżniono minima w kolumnach. Liczba konfiguracji i powtórzeń może się różnić między metodami.",
    )
    panels = []
    for i, g in groups:
        rows = ranking(g).set_index("method")
        base = solvers[i] if ref else rows["min"].min()
        rows["gap"] = 100 * (rows["min"] - base) / base if base > 0 else np.nan
        panels.append((i, rows, base))
    scale = max(1, max(r.gap.abs().max() for _, r, _ in panels))
    w = 0.76 / len(groups)
    step = 0.48 / len(names)
    text(fig, 0.047, 0.676, "METODA", 11, MUTED, True, mono=True)
    for j, m in enumerate(names):
        y = 0.612 - step * (j + 0.5)
        name, c, s = method(m)
        dot(fig, 0.055, y, c, 9, s)
        text(fig, 0.07, y, name, 13 if len(name) < 10 else 11, INK, True)
    for j, (i, rows, base) in enumerate(panels):
        x = 0.197 + j * w
        text(fig, x + 0.012, 0.696, i.replace("_", " "), 16, INK, True)
        text(
            fig,
            x + 0.012,
            0.652,
            ("Solver   " if ref else "Minimum   ") + number(base),
            11.5,
            MUTED,
        )
        for k, m in enumerate(names):
            y = 0.612 - step * (k + 0.5)
            if m not in rows.index:
                text(fig, x + 0.012, y, "—", 15, MUTED)
                continue
            r = rows.loc[m]
            best = r["min"] == rows["min"].min()
            if best:
                rect(fig, x + 0.003, y - step * 0.45, w - 0.008, step * 0.90, "#DDF4EE")
            c = TEAL if r.gap <= 0 else ORANGE
            text(
                fig,
                x + 0.012,
                y + step * 0.112,
                number(r["min"]),
                15 if len(names) <= 6 else 12,
                INK,
                best,
            )
            if pd.notna(r.gap):
                text(
                    fig,
                    x + w - 0.016,
                    y + step * 0.112,
                    percent(r.gap),
                    12,
                    c,
                    True,
                    "right",
                )
                zero = x + w * 0.49
                z = y - step * 0.196
                line(fig, x + 0.013, z, x + w - 0.017, z, "#C5D4DD", 1.3)
                line(fig, zero, z - 0.007, zero, z + 0.007, MUTED)
                end = zero + r.gap / scale * w * 0.408
                line(fig, zero, z, end, z, c, 4)
                dot(fig, end, z, c, 4)
    line(fig, 0.047, 0.617, 0.953, 0.617)
    return fig


def routes(instance, points, pair, matrix):
    (a, cost_a, ta), (b, cost_b, tb) = pair
    left, right = method(a)[0], method(b)[0]
    change = 100 * (cost_b - cost_a) / cost_a
    title = f"{right} i {left} uzyskały tę samą długość"
    if abs(change) > 1e-8:
        title = (
            f"{right} skraca trasę o {number(-change)}% względem {left}"
            if change < 0
            else f"{right} wydłuża trasę o {number(change)}% względem {left}"
        )
    fig = page(
        "Porównanie tras",
        instance,
        title,
        "Najlepsza zapisana trasa każdej z dwóch metod. Oba rysunki mają tę samą skalę i układ miast.",
        "Rzut MDS 2D przybliża położenie miast. Długości pochodzą z macierzy odległości i obejmują powrót do startu.",
        True,
    )
    line(fig, 0.5, 0.136, 0.5, 0.716, "#29435C")
    for j, (m, cost, tour) in enumerate(pair):
        x = 0.047 + 0.474 * j
        color = (GOLD, MINT)[j]
        text(fig, x, 0.682, method(m)[0], 17, color, True)
        text(fig, x + 0.431, 0.682, number(cost), 23, "white", True, "right")
        ax = fig.add_axes([x, 0.196, 0.431, 0.426])
        ax.set_axis_off()
        ax.set_aspect("equal")
        ax.margins(0.052)
        path = points[tour + [tour[0]]]
        for width, alpha in ((9, 0.042), (4, 0.1), (1.65, 0.98)):
            ax.plot(*path.T, color=color, alpha=alpha, lw=width)
        ax.scatter(
            *points.T,
            s=23 if len(tour) < 95 else 14,
            c="white",
            edgecolors=NIGHT,
            lw=0.8,
            zorder=3,
        )
        ax.plot(*path[-2:].T, c=NIGHT, lw=3)
        ax.plot(*path[-2:].T, c="white", ls=(0, (3, 1.7)), lw=2.2)
        ax.scatter(*path[0], s=215, c=NIGHT, edgecolors=color, lw=1.8, zorder=4)
        ax.scatter(*path[0], s=42, c=color, zorder=5)
        text(fig, x, 0.148, f"Start w mieście {tour[0]+1}", 11.5, LIGHT)
        line(fig, x + 0.188, 0.148, x + 0.213, 0.148, "white", 2, linestyle="--")
        text(
            fig,
            x + 0.221,
            0.148,
            f"Powrót   {tour[-1]+1} → {tour[0]+1}   ·   "
            + number(matrix[tour[-1], tour[0]]),
            11.5,
            "white",
        )
    return fig


def tradeoff(instance, group, solver):

    xlabel = "Średni czas obliczeń"
    quantity = "długość trasy" if instance.startswith("TSP") else "czas zakończenia"
    log = (
        group.mean_time_s.min() > 0
        and group.mean_time_s.max() / group.mean_time_s.min() > 25
    )
    if log:
        xlabel += "   ·   skala logarytmiczna"
    fig = page(
        "Czas i jakość",
        instance,
        "Ile czasu kosztuje lepszy wynik?",
        "Każdy punkt oznacza jedną konfigurację. Im niżej i bardziej w lewo, tym lepszy wynik i krótsze obliczenia.",
        "Schodki pokazują najlepszą średnią przy danym limicie czasu. Obręcze wskazują najlepsze średnie poszczególnych metod.",
    )
    ax = fig.add_axes([0.102, 0.213, 0.535, 0.447], facecolor="none")
    text(fig, 0.047, 0.716, "Średnia " + quantity, 12, INK, True)
    text(fig, 0.37, 0.148, xlabel, 11.5, MUTED, False, "center")
    if log:
        ax.set_xscale("log")
    else:
        ax.xaxis.set_major_locator(MaxNLocator(6))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, pos: duration(x)))
    ax.yaxis.set_major_locator(MaxNLocator(6))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, pos: number(x)))
    ax.tick_params(which="both", length=0, labelsize=10.5, colors=MUTED, pad=8)
    ax.grid(which="major", color=RULE, lw=0.85)
    ax.spines[:].set_visible(False)
    ax.margins(0.055, 0.11)
    if solver:
        ax.axhline(solver, ls=(0, (5, 3)), color=ORANGE, lw=1.25)
        text(
            fig,
            0.637,
            0.716,
            "– –  Solver   " + number(solver),
            11,
            ORANGE,
            True,
            "right",
        )
    frontier = group.groupby("mean_time_s")["mean"].min().cummin()
    ax.step(frontier.index, frontier, where="post", color="#70899F", lw=1.6)
    line(fig, 0.68, 0.14, 0.68, 0.726)
    text(fig, 0.71, 0.716, "NAJNIŻSZE ŚREDNIE", 11, MUTED, True, mono=True)
    rows = group.sort_values(["mean", "mean_time_s"]).drop_duplicates("method")
    for k, (_, r) in enumerate(rows.iterrows()):
        data = group[group.method == r.method]
        name, c, s = method(r.method)
        ax.scatter(
            data.mean_time_s,
            data["mean"],
            color=c,
            s=73,
            marker=s,
            alpha=0.84,
            edgecolors=PAPER,
            lw=0.85,
            zorder=3,
        )
        ax.scatter(
            r.mean_time_s,
            r["mean"],
            s=195,
            marker="o",
            facecolors="none",
            edgecolor=c,
            lw=1.5,
            zorder=4,
        )
        y = 0.678 - (k + 0.5) * 0.546 / len(rows)
        dot(fig, 0.718, y + 0.016, c, 8, s)
        text(fig, 0.735, y + 0.016, name, 11 if len(name) > 10 else 12.5, INK, True)
        text(fig, 0.953, y + 0.016, number(r["mean"]), 13, INK, True, "right")
        text(fig, 0.735, y - 0.021, f"Warianty  {len(data)}", 10.5, MUTED)
        text(fig, 0.953, y - 0.021, duration(r.mean_time_s), 11, MUTED, False, "right")
    return fig


def comparison(instance, data, solver, key="method", constants=(), scale=None):
    if scale is None:
        scale = data
    name = key.removeprefix("param_")
    ranking_view = key == "method"
    title = PARAMETERS.get(name, name.replace("_", " ").capitalize())
    label = method(data.algorithm.iloc[0])[0]
    footer = "    ·    ".join(constants)
    if ranking_view:
        title = "Najlepsze konfiguracje każdej metody"
        footer = "Wybór według minimum, następnie średniej i czasu. Wszystkie miary w wierszu pochodzą z tej samej konfiguracji."
    elif key != "algorithm":
        title = f"{label}   /   {title}"
    length = "Długość trasy" if instance.startswith("TSP") else "Czas zakończenia"
    ref = "Solver   " + number(solver) if solver else "Brak wyniku Solvera"
    caption = f"{length}     •     {ref}     •     " + (
        "Im mniej, tym lepiej."
        if not solver
        else "Różnica procentowa dotyczy minimum względem Solvera."
    )
    fig = page(
        "Ranking metod" if ranking_view else "Wpływ parametru   /   " + name,
        instance,
        title,
        caption,
        "",
    )
    wrapped = textwrap.fill(footer, width=135, break_long_words=False)
    text(fig, 0.047, 0.05, wrapped, 10 if len(wrapped) < 265 else 8.5, MUTED)
    for x, s in (
        (0.047, "METODA" if ranking_view else "WARIANT"),
        (0.569, "MINIMUM"),
        (0.664, "ŚREDNIA"),
        (0.756, "ODCH. STD"),
        (0.86, "ŚR. CZAS"),
        (0.953, "RÓŻNICA"),
    ):
        text(
            fig, x, 0.683, s, 10.6, MUTED, True, "left" if x == 0.047 else "right", True
        )
    lo, hi = scale["min"].min(), scale["mean"].max()
    span = hi - lo or 1

    def pos(v):
        return 0.213 + 0.25 * (v - lo) / span

    dot(fig, 0.212, 0.683, TEAL, 7)
    text(fig, 0.224, 0.683, "minimum", 11, TEAL, True)
    dot(fig, 0.325, 0.683, BLUE, 7, "D")
    text(fig, 0.338, 0.683, "średnia", 11, BLUE, True)
    line(fig, 0.047, 0.639, 0.953, 0.639)
    step = 0.487 / len(data)
    for j, (_, r) in enumerate(data.iterrows()):
        center = 0.638 - (j + 0.5) * step
        y = center
        if ranking_view and len(data) <= 5 and len(str(r.parameters)) <= 110:
            y += 0.013
            detail = str(r.parameters)
            if "runs" in r:
                detail += (
                    f"    ·    próby {r.runs}    ·    ziarno {r.base_seed}"
                    if "base_seed" in r
                    else f"    ·    próby {r.runs}"
                )
            text(fig, 0.055, y - 0.041, detail, 9.5, MUTED, mono=True)
        value = r[key]
        if key in ("method", "algorithm"):
            value = method(value)[0]
        elif name == "start":
            value = "Losowe" if value == "None" else str(int(value) + 1)
        elif name == "t0" and value == "None":
            value = "Automatyczna"
        else:
            try:
                value = number(float(value), 6)
            except ValueError:
                value = str(value)
        if name == "selection":
            value = value.replace(".", ",")
        if r["min"] == lo:
            rect(fig, 0.044, center - step * 0.45, 0.913, step * 0.90, "#E1F4F0")
            rect(fig, 0.044, center - step * 0.45, 0.003, step * 0.90, TEAL)
        if j:
            line(fig, 0.047, center + step * 0.5, 0.953, center + step * 0.5, RULE, 0.7)
        text(
            fig,
            0.055,
            y,
            textwrap.fill(value, 22),
            11.5 if len(value) < 16 else 10,
            INK,
            True,
        )
        a, b = pos(r["min"]), pos(r["mean"])
        line(fig, 0.213, y, 0.463, y, "#C8D6E0", 1.3)
        line(fig, a, y, b, y, "#709BAD", 3.7)
        dot(fig, a, y, TEAL, 11, "o", TEAL)
        dot(fig, b, y, BLUE, 7, "D", PAPER)
        text(fig, 0.569, y, number(r["min"]), 13, TEAL, True, "right")
        text(fig, 0.664, y, number(r["mean"]), 12.5, BLUE, True, "right")
        for x, col, color in (
            (0.756, "std", "#9161BD"),
            (0.86, "mean_time_s", "#508AA2"),
        ):
            v = r[col]
            missing = pd.isna(v) or (col == "std" and r.get("runs", 2) == 1)
            label = (
                "—" if missing else duration(v) if col == "mean_time_s" else number(v)
            )
            text(fig, x, y + 0.006, label, 12, INK, False, "right")
            if not missing and scale[col].max() > 0:
                line(fig, x - 0.066, y - 0.021, x, y - 0.021, "#D6E2E9", 3)
                if v:
                    line(
                        fig,
                        x - 0.066,
                        y - 0.021,
                        x - 0.066 + 0.066 * v / scale[col].max(),
                        y - 0.021,
                        color,
                        3,
                    )
        gap = 100 * (r["min"] - solver) / solver if solver else 0
        text(
            fig,
            0.953,
            y,
            percent(gap) if solver else "—",
            12,
            TEAL if gap <= 0 else ORANGE,
            True,
            "right",
        )
    text(
        fig,
        0.047,
        0.126,
        "Zielone tło wyróżnia minimum. Słupki odchylenia i czasu mają osobne skale od zera. Kreska oznacza brak danych lub jedną próbę.",
        10,
        MUTED,
    )
    return fig


def starts(instance, values):
    best = values.idxmin()
    worst = values.idxmax()
    fig = page(
        "Lab 1    /    Najbliższy sąsiad",
        instance,
        f"NN ze startem w mieście {best} daje najkrótszą trasę",
        "Każdy punkt odpowiada innemu miastu startowemu. Wszystkie trasy wracają do miasta, z którego wyruszyły.",
        "Numery miast są etykietami. Położenie obok siebie na osi nie oznacza bliskości geograficznej.",
    )
    for j, (label, val, c) in enumerate(
        (
            (f"MINIMUM    /    START {best}", values.min(), TEAL),
            ("ŚREDNIA ZE STARTÓW", values.mean(), BLUE),
            (f"MAKSIMUM    /    START {worst}", values.max(), ORANGE),
        )
    ):
        x = 0.047 + j * 0.31
        text(fig, x, 0.68, label, 11, c, True, mono=True)
        text(fig, x, 0.613, number(val), 23, INK, True)
    ax = fig.add_axes([0.103, 0.21, 0.844, 0.31], facecolor="none")
    ax.axhline(values.mean(), color=BLUE, ls="--", lw=1.5)
    c = np.where(
        values == values.min(),
        TEAL,
        np.where(values == values.max(), ORANGE, "#567D98"),
    )
    ax.vlines(values.index, values.mean(), values, color=c, alpha=0.55, lw=1.6)
    ax.scatter(values.index, values, color=c, s=38, edgecolor=PAPER, lw=0.6, zorder=3)
    ax.scatter(
        [best, worst],
        [values.min(), values.max()],
        color=[TEAL, ORANGE],
        s=120,
        edgecolor=PAPER,
        lw=1,
        zorder=4,
    )
    ax.set_xticks(np.r_[1, np.arange(10, len(values) - 3, 10), len(values)])
    ax.yaxis.set_major_locator(MaxNLocator(5))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, pos: number(x)))
    ax.margins(0.01, 0.12)
    ax.tick_params(length=0, labelsize=11, colors=MUTED, pad=8)
    ax.grid(axis="y", color=RULE)
    ax.spines[:].set_visible(False)
    text(fig, 0.52, 0.139, "Miasto startowe", 11.5, MUTED, False, "center")
    return fig
