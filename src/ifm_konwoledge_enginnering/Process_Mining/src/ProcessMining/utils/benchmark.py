from pathlib import Path

import pandas as pd
import pm4py


def _is_sound(net, im, fm):
    """Zwraca True/False, a None, gdy nie da się tego sprawdzić (np. sieć nie jest workflow-net)."""
    try:
        result = pm4py.check_soundness(net, im, fm)
    except Exception:
        return None
    # w zależności od wersji pm4py wynik to bool albo krotka (bool, diagnostyka)
    return bool(result[0]) if isinstance(result, tuple) else bool(result)


def score_model(model, log) -> dict:
    net, im, fm = model.net, model.initial, model.final

    fit = pm4py.fitness_token_based_replay(log, net, im, fm)
    fitness = fit["log_fitness"]
    precision = pm4py.precision_token_based_replay(log, net, im, fm)
    generalization = pm4py.generalization_tbr(log, net, im, fm)
    simplicity = pm4py.simplicity_petri_net(net, im, fm)

    denom = fitness + precision
    f1 = 2 * fitness * precision / denom if denom > 0 else 0.0

    return {
        "miejsca": len(net.places),
        "przejścia": len(net.transitions),
        "poprawność (soundness)": _is_sound(net, im, fm),
        "dopasowanie": fitness,
        "pasujące przypadki [%]": fit["percentage_of_fitting_traces"],
        "precyzja": precision,
        "uogólnienie": generalization,
        "prostota": simplicity,
        "f1 (średnia harmoniczna)": f1,
    }

def compare(models: dict, log) -> pd.DataFrame:
    rows = {name: score_model(model, log) for name, model in models.items()}
    return pd.DataFrame.from_dict(rows, orient="index")


def _model_items(models) -> list[tuple[str, object]]:
    if isinstance(models, dict):
        return list(models.items())
    items = []
    for i, model in enumerate(models, start=1):
        name = getattr(model, "name", "") or f"model_{i}"
        items.append((name, model))
    # rozróżnij duplikaty nazw
    seen: dict[str, int] = {}
    unique = []
    for name, model in items:
        count = seen.get(name, 0) + 1
        seen[name] = count
        unique.append((f"{name} ({count})" if count > 1 else name, model))
    return unique


def process_tree(model):
    """Zwraca drzewo procesu modelu; gdy brak, próbuje konwersji z sieci Petriego."""
    # pozwól przekazać sam obiekt ProcessTree
    try:
        from pm4py.objects.process_tree.obj import ProcessTree

        if isinstance(model, ProcessTree):
            return model
    except Exception:
        pass

    tree = getattr(model, "tree", None)
    if tree is not None:
        return tree
    try:
        return pm4py.convert_to_process_tree(model.net, model.initial, model.final)
    except Exception as exc:
        name = getattr(model, "name", repr(model))
        raise ValueError(f"Nie udało się uzyskać drzewa procesu dla {name!r}: {exc}") from exc


def _footprints(tree) -> dict:
    return pm4py.discover_footprints(tree)


def _jaccard(left: set, right: set) -> float:
    if not left and not right:
        return 1.0
    union = left | right
    return (len(left & right) / len(union)) if union else 1.0


def process_tree_similarity(left, right) -> dict:
    """Podobieństwo dwóch drzew procesów na podstawie footprintów (0..1)."""
    left_fp = _footprints(process_tree(left))
    right_fp = _footprints(process_tree(right))
    sequence = _jaccard(left_fp["sequence"], right_fp["sequence"])
    parallel = _jaccard(left_fp["parallel"], right_fp["parallel"])
    activities = _jaccard(left_fp["activities"], right_fp["activities"])
    start = _jaccard(left_fp["start_activities"], right_fp["start_activities"])
    end = _jaccard(left_fp["end_activities"], right_fp["end_activities"])
    # ważona średnia: relacje sekwencji/równoległości są najważniejsze
    score = 0.35 * sequence + 0.25 * parallel + 0.2 * activities + 0.1 * start + 0.1 * end
    return {
        "podobieństwo": score,
        "sekwencje (Jaccard)": sequence,
        "równoległość (Jaccard)": parallel,
        "aktywności (Jaccard)": activities,
        "start (Jaccard)": start,
        "koniec (Jaccard)": end,
    }


def compare_process_trees(models, out_dir=None, rankdir: str = "TB", fmt: str = "png") -> pd.DataFrame:
    """Rysuje drzewa procesów modeli i zwraca tabelę porównawczą (z podobieństwem).

    Dla każdych dwóch modeli liczona jest miara podobieństwa footprintów (0..1).
    Gdy `out_dir` jest podane, obrazy drzew są zapisywane do katalogu.
    """
    items = _model_items(models)
    trees: dict[str, object] = {}
    rows = []
    for name, model in items:
        row = {"model": name}
        try:
            tree = process_tree(model)
            trees[name] = tree
            row["drzewo"] = "ok"
            row["błąd"] = None
            if out_dir is not None:
                target = Path(out_dir) / f"{_safe_name(name)}.{fmt}"
                target.parent.mkdir(parents=True, exist_ok=True)
                pm4py.save_vis_process_tree(tree, str(target), rankdir=rankdir, bgcolor="white")
                row["plik"] = str(target)
            else:
                row["plik"] = None
        except Exception as exc:
            row["drzewo"] = "brak"
            row["błąd"] = str(exc)
            row["plik"] = None
        rows.append(row)

    result = pd.DataFrame(rows).set_index("model")
    names = list(trees)
    # macierz podobieństwa dla modeli, którym udało się uzyskać drzewo
    for i, left in enumerate(names):
        for j, right in enumerate(names):
            if i == j:
                value = 1.0
            elif j < i:
                value = result.loc[right, f"podobieństwo do: {left}"]
            else:
                value = process_tree_similarity(trees[left], trees[right])["podobieństwo"]
            result.loc[left, f"podobieństwo do: {right}"] = value
    return result


def show_process_trees(models, *, rankdir: str = "TB", figsize=(16, 6), titles=None):
    """Wyświetla drzewa procesów modeli obok siebie (do notebooka) i zwraca (fig, axes, similarity)."""
    import matplotlib.image as mpimg
    import matplotlib.pyplot as plt
    import tempfile

    items = _model_items(models)
    n = len(items)
    if n == 0:
        raise ValueError("Brak modeli do wyświetlenia")

    fig, axes = plt.subplots(1, n, figsize=figsize, squeeze=False)
    axes = axes[0]
    trees = {}
    for ax, (name, model) in zip(axes, items):
        ax.set_axis_off()
        ax.set_title((titles or {}).get(name, name))
        try:
            tree = process_tree(model)
            trees[name] = tree
            from pm4py.visualization.process_tree import visualizer as pt_vis

            gviz = pt_vis.apply(tree, parameters={"rankdir": rankdir, "bgcolor": "white"})
            with tempfile.TemporaryDirectory() as tmp:
                image_path = gviz.render(filename="tree", directory=tmp, format="png", cleanup=True)
                ax.imshow(mpimg.imread(image_path))
        except Exception as exc:
            ax.text(0.5, 0.5, f"Brak drzewa\n{exc}", ha="center", va="center", wrap=True)

    for ax in axes[n:]:
        ax.set_axis_off()

    similarity = None
    names = list(trees)
    if len(names) >= 2:
        left, right = names[0], names[1]
        similarity = process_tree_similarity(trees[left], trees[right])
        similarity["model_a"] = left
        similarity["model_b"] = right
        fig.suptitle(
            f"Podobieństwo drzew: {similarity['podobieństwo']:.1%} "
            f"(sekwencje {similarity['sekwencje (Jaccard)']:.1%}, "
            f"równoległość {similarity['równoległość (Jaccard)']:.1%})",
            fontsize=11,
        )

    fig.tight_layout()
    return fig, axes, similarity


def _safe_name(name: str) -> str:
    safe = "".join(ch if ch.isalnum() or ch in ("-", "_", ".") else "_" for ch in str(name)).strip("._")
    return safe or "model"
