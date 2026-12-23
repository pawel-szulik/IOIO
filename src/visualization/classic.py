"""Standalone charts for the report and the offline viewer."""

import textwrap

import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter, MaxNLocator

from src.algorithms.improvements.improvement_1 import intersects
from src.visualization import charts as c

VIOLET = "#7749AB"


def canvas(section, instance, title, caption, notes):
    fig = c.page(section, instance, title, caption, "")
    c.text(
        fig,
        0.047,
        0.05,
        textwrap.fill(notes, 135),
        10 if len(notes) < 250 else 8.5,
        c.MUTED,
    )
    return fig


def grid(ax, axis):
    ax.set_facecolor("none")
    ax.set_axisbelow(True)
    ax.spines[:].set_visible(False)
    ax.tick_params(which="both", length=0, labelsize=11, colors=c.MUTED, pad=10)
    ax.grid(axis=axis, color=c.RULE, linewidth=0.9)
    target = ax.yaxis if axis == "y" else ax.xaxis
    target.set_major_locator(MaxNLocator(6))
    target.set_major_formatter(FuncFormatter(lambda x, pos: c.number(x, 3)))


def category(key, value):
    if key in ("method", "algorithm"):
        return c.method(value)[0]
    if key == "param_start":
        return "Losowe" if value == "None" else str(int(value) + 1)
    if value == "None":
        return "Auto"
    if key == "param_keep_ratio":
        return c.number(100 * float(value)) + "%"
    try:
        return c.number(float(value), 6)
    except ValueError:
        return str(value).replace(".", ",")


def quality(fig, rows, labels, numeric, solver):
    ax = fig.add_axes([0.111, 0.215, 0.81, 0.436])
    grid(ax, "y")
    one = (rows["min"] == rows["mean"]).all()
    series = [("min", c.TEAL, "o", "Minimum = średnia" if one else "Minimum")]
    if not one:
        series.append(("mean", c.BLUE, "D", "Średnia"))
    x = np.arange(len(rows))
    positions = x
    if numeric is not None:
        positions = numeric
        # Uneven numerical spacing is informative only when the labels still fit.
        if np.diff(positions).min() < np.ptp(positions) * 0.10:
            positions = x
            c.text(
                fig,
                0.95,
                0.711,
                "Równe odstępy między wariantami",
                10.5,
                c.MUTED,
                align="right",
            )
    for j, (col, color, marker, label) in enumerate(series):
        c.dot(fig, 0.116 + 0.175 * j, 0.711, color, 8, marker)
        c.text(fig, 0.13 + 0.175 * j, 0.711, label, 12, color, True)
        values = rows[col].to_numpy()
        if numeric is not None:
            ax.plot(
                positions,
                values,
                color=color,
                marker=marker,
                lw=2.7,
                ms=10,
                mec=c.PAPER,
                mew=1.5,
            )
            for pos, v in zip(positions, values):
                ax.annotate(
                    c.number(v),
                    (pos, v),
                    xytext=(0, 12 if j or one else -20),
                    textcoords="offset points",
                    ha="center",
                    fontsize=11.5,
                    color=color,
                    weight="bold",
                    bbox=dict(facecolor=c.PAPER, edgecolor="none", pad=0.6, alpha=0.88),
                )
        else:
            width = 0.32 if len(rows) > 2 else 0.25
            bars = ax.bar(
                x + (j - (len(series) - 1) / 2) * width,
                values,
                width * 0.92,
                color=color,
            )
            ax.bar_label(
                bars,
                labels=[c.number(v) for v in values],
                padding=6,
                fontsize=11.5 if len(rows) <= 5 else 9.5,
                color=color,
                weight="bold",
                rotation=90 if len(rows) > 5 else 0,
            )
    if solver:
        ax.axhline(solver, color=c.ORANGE, ls=(0, (4, 3)), lw=1.6, zorder=1.5)
        c.text(
            fig, 0.477, 0.711, "– –  Solver   " + c.number(solver), 11.5, c.ORANGE, True
        )
    if numeric is not None:
        ax.margins(x=0.065, y=0.21)
    else:
        ax.set_ylim(
            0,
            max(rows["mean"].max(), solver or 0, 1) * (1.36 if len(rows) > 5 else 1.18),
        )
    ax.set_xticks(
        positions,
        [textwrap.fill(t, 15) for t in labels],
        fontsize=10 if len(labels) > 6 else 12,
    )


def horizontal(fig, labels, values, kind):
    ax = fig.add_axes([0.221, 0.199, 0.626, 0.50])
    grid(ax, "x")
    vals = np.asarray(values, dtype=float)
    y = np.arange(len(vals))
    ax.set_yticks(y, [textwrap.fill(t, 21) for t in labels])
    ax.set_ylim(len(y) - 0.4, -0.6)
    valid = np.isfinite(vals)
    low, high = vals[valid].min(), vals[valid].max()
    colors = {"czas": c.BLUE, "odchylenie": VIOLET}
    log = kind == "czas" and low > 0 and high / low > 80
    if log:
        ax.set_xscale("log")
        ax.set_xlim(low * 0.64, high * 1.52)
    elif kind == "gap":
        span = max(high - low, abs(low), abs(high), 0.01)
        ax.set_xlim(min(0, low) - 0.08 * span, max(0, high) + 0.09 * span)
        ax.axvline(0, color=c.INK, lw=1.2)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, p: c.number(v, 3) + "%"))
    else:
        ax.set_xlim(0, high * 1.07 if high else 1)
    if kind == "czas":
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, p: c.duration(v)))
        if log:
            c.text(
                fig, 0.95, 0.135, "Skala logarytmiczna", 10.5, c.MUTED, align="right"
            )
    if high == low == 0:
        ax.set_xticks([0])
    for j, v in enumerate(vals):
        col = colors[kind] if kind != "gap" else c.TEAL if v <= 0 else c.ORANGE
        if not valid[j]:
            formatted = "—"
        else:
            formatted = (
                c.duration(v)
                if kind == "czas"
                else c.percent(v) if kind == "gap" else c.number(v)
            )
            if log:
                ax.hlines(j, ax.get_xlim()[0], v, color="#AFC6E9", lw=3)
                ax.scatter(v, j, s=140, color=col, zorder=3, edgecolor=c.PAPER)
            elif v == 0:
                ax.scatter(0, j, s=64, color=col, zorder=4, clip_on=False)
            else:
                ax.barh(j, v, height=min(0.51, len(y) * 0.152), color=col)
        ax.text(
            1.165,
            j,
            formatted,
            ha="right",
            va="center",
            color=col,
            fontsize=13,
            weight="bold",
            transform=ax.get_yaxis_transform(),
        )


def series_pages(instance, rows, solver, key="method", constants=()):
    title = key.removeprefix("param_")
    ranking = key == "method"
    numeric = None
    if ranking:
        section = "Porównanie metod"
        context = "Najlepsza konfiguracja każdej metody według minimum."
        notes = "Minimum, średnia, czas i odchylenie dotyczą tej samej konfiguracji. Liczba prób może się różnić między metodami."
    else:
        section = c.method(rows.algorithm.iloc[0])[0] + "   /   " + title
        if key == "algorithm":
            section = "Usprawnienie 1   /   NN"
        if title == "keep_ratio":
            section = "Usprawnienie 2   /   IHC"
        context = c.PARAMETERS.get(title, title.replace("_", " ").capitalize())
        notes = "    ·    ".join(constants)
        numbers = pd.to_numeric(rows[key], errors="coerce")
        if numbers.notna().all() and numbers.is_unique and title != "start":
            rows = rows.loc[numbers.sort_values().index]
            numeric = numbers.sort_values().to_numpy(dtype=float)
        if key == "algorithm":
            rows = rows.sort_values("algorithm", ascending=False)
    labels = [category(key, v) for v in rows[key]]
    obj = "Długość trasy" if instance.startswith("TSP") else "Czas zakończenia"
    prefix = f"{instance}_" + (
        "metody" if ranking else f"{rows.algorithm.iloc[0]}_{title}"
    )
    if key == "algorithm":
        prefix = instance + "_U1_NN"
    if title == "keep_ratio":
        prefix = instance + "_U2_IHC"

    def base(label, explain):
        return canvas(
            section, instance, label, context + "     •     " + explain, notes
        )

    fig = base(obj, "Niższa wartość oznacza lepsze rozwiązanie.")
    quality(fig, rows, labels, numeric, solver)
    yield prefix + "_wynik", fig
    fig = base("Średni czas obliczeń", "Czas jednego uruchomienia.")
    horizontal(fig, labels, rows.mean_time_s, "czas")
    yield prefix + "_czas", fig
    std = rows["std"].copy()
    if "runs" in rows:
        std = std.mask(rows.runs < 2)
    if std.notna().any():
        fig = base(
            "Odchylenie standardowe",
            "Mniejsze rozproszenie oznacza bardziej powtarzalne wyniki.",
        )
        horizontal(fig, labels, std, "odchylenie")
        yield prefix + "_odchylenie", fig
    if solver:
        fig = base(
            "Różnica względem Solvera",
            f"Solver   {c.number(solver)}     •     Wynik ujemny oznacza lepsze minimum.",
        )
        horizontal(fig, labels, 100 * (rows["min"] - solver) / solver, "gap")
        yield prefix + "_gap", fig


def restart_effect(instance, rows, fixed):
    """Compare only with the zero-ratio row from the same controlled experiment."""
    ratios = rows.param_keep_ratio.astype(float)
    if not ratios.is_unique or not (ratios == 0).any():
        return
    base = rows.loc[ratios == 0].iloc[0]
    if base["mean"] <= 0 or base["min"] <= 0:
        return
    variants = rows.loc[ratios[ratios > 0].sort_values().index]
    if variants.empty:
        return
    for start in range(0, len(variants), 8):
        part = variants.iloc[start : start + 8]
        fig = canvas(
            "Usprawnienie 2   /   IHC",
            instance,
            "Co daje zachowanie fragmentów trasy?",
            "Zmiana względem pełnego restartu (0%). Ujemna wartość oznacza krótszą trasę.",
            "    ·    ".join(fixed),
        )
        ax = fig.add_axes([0.17, 0.203, 0.718, 0.43])
        grid(ax, "x")
        gap = 100 * (
            part[["min", "mean"]].astype(float) / base[["min", "mean"]].astype(float)
            - 1
        )
        low = min(0, gap.min().min())
        high = max(0, gap.max().max())
        span = max(high - low, 0.01)
        ax.set_xlim(low - 0.15 * span, high + 0.15 * span)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x, pos: c.number(x, 3) + "%"))
        ax.axvline(0, lw=1.25, color=c.INK)
        y = np.arange(len(part))
        ax.set_yticks(
            y,
            [category("param_keep_ratio", v) for v in part.param_keep_ratio],
            weight="bold",
            fontsize=13,
        )
        ax.set_ylim(len(part) - 0.46, -0.54)
        for j, (key, label, col) in enumerate(
            [("min", "Minimum", c.TEAL), ("mean", "Średnia", c.BLUE)]
        ):
            c.dot(fig, 0.172 + 0.32 * j, 0.706, col, 9, "s")
            c.text(
                fig,
                0.188 + 0.32 * j,
                0.706,
                f"{label} przy 0%    {c.number(base[key])}",
                12,
                col,
                True,
            )
            for i, v in enumerate(gap[key]):
                h = i + (j - 0.5) * 0.37
                ax.barh(h, v, color=col, height=0.29)
                if v == 0:
                    ax.scatter(0, h, color=col, s=35, zorder=4)
                ax.annotate(
                    c.percent(v),
                    (v, h),
                    xytext=(-8 if v < 0 else 8, 0),
                    textcoords="offset points",
                    va="center",
                    ha="right" if v < 0 else "left",
                    fontsize=11.5,
                    weight="bold",
                    color=col,
                )
        c.text(fig, 0.047, 0.705, "KEEP_RATIO", 10, c.MUTED, True, mono=True)
        yield instance + "_U2_restart", fig


def crossing_edges(points, tour):
    xy = (points / np.max(abs(points))).tolist()
    edges = list(zip(tour, tour[1:] + tour[:1]))
    marked = set()
    count = 0
    for i, (a, b) in enumerate(edges):
        for j in range(i + 2, len(edges)):
            if i == 0 and j == len(edges) - 1:
                continue
            u, v = edges[j]
            if intersects(xy[a], xy[b], xy[u], xy[v]):
                marked.update((i, j))
                count += 1
    return count, marked


def correction(instance, panel, reconstructed=False):
    start = panel["routes"]["nn"]["tour"][0] - 1
    points = np.array(panel["xy"])
    routes = []
    for name in ("nn", "geometric_nn"):
        record = panel["routes"][name]
        tour = [v - 1 for v in record["tour"]]
        count, marked = crossing_edges(points, tour)
        routes.append((tour, record["cost"], count, marked))
    fig = c.page(
        "Usprawnienie 1   /   NN",
        instance,
        "Które połączenia przecinają się na mapie?",
        f"Obie trasy zaczynają się w mieście {start+1}. Kolorem wyróżniono odcinki tworzące przecięcia w rzucie MDS.",
        (
            "Odtworzono trasy dla wskazanego startu i sprawdzono ich koszty z CSV. "
            if reconstructed
            else "Liczba przecięć dotyczy par odcinków na mapie 2D. "
        )
        + "Długość cyklu uwzględnia powrót.",
        True,
    )
    c.line(fig, 0.5, 0.136, 0.5, 0.716, "#29435C")
    for j, (tour, cost, count, marked) in enumerate(routes):
        x = 0.047 + j * 0.474
        color = c.GOLD if marked else c.MINT
        c.text(fig, x, 0.682, ("NN", "NN po korekcie")[j], 16, "white", True)
        c.text(
            fig, x + 0.429, 0.682, f"Pary przecięć   {count}", 15, color, True, "right"
        )
        ax = fig.add_axes([x, 0.196, 0.431, 0.426])
        ax.set_axis_off()
        ax.set_aspect("equal")
        ax.margins(0.052)
        path = points[tour + [tour[0]]]
        ax.plot(*path[:-1].T, lw=1.9, color="#819DBB" if marked else color)
        for i in marked:
            if i != len(tour) - 1:
                ax.plot(*path[i : i + 2].T, color=color, lw=3)
        ax.plot(
            *path[-2:].T,
            lw=2.3,
            color=color if len(tour) - 1 in marked else "white",
            ls=(0, (3, 1.8)),
        )
        ax.scatter(*points.T, c="white", edgecolors=c.NIGHT, s=26, zorder=3)
        ax.scatter(*path[0], facecolors="none", edgecolors="white", s=210, zorder=4)
        c.text(fig, x, 0.148, f"Powrót   {tour[-1]+1} → {tour[0]+1}", 12, c.LIGHT)
        c.text(fig, x + 0.225, 0.148, "Cykl", 12, c.LIGHT)
        c.text(fig, x + 0.429, 0.148, c.number(cost), 17, "white", True, "right")
    yield instance + "_U1_przeciecia", fig
