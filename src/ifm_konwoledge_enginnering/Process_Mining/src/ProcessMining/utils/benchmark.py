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
