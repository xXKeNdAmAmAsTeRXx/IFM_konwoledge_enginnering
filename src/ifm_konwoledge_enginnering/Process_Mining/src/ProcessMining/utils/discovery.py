import numpy as np
import pm4py
from sklearn.model_selection import KFold

from ProcessMining.utils.benchmark import score_model
from ProcessMining.utils.models import BaseModel

CASE = "case:concept:name"
DEFAULT_THRESHOLDS = tuple(float(value) for value in np.round(np.arange(0, 11) / 10, 1))


def discover_im(log) -> BaseModel:
    tree = pm4py.discover_process_tree_inductive(log)
    net, initial, final = pm4py.convert_to_petri_net(tree)
    return BaseModel(net, initial, final, name="IM", tree=tree)


def discover_imf(log, noise_threshold: float = 0.0) -> BaseModel:
    tree = pm4py.discover_process_tree_inductive(log, noise_threshold=noise_threshold)
    net, initial, final = pm4py.convert_to_petri_net(tree)
    return BaseModel(
        net,
        initial,
        final,
        name=f"IMf (próg={noise_threshold:g})",
        params={"threshold": noise_threshold},
        tree=tree,
    )

def discover_alpha(log) -> BaseModel:
    alpha_net, alpha_im, alpha_fm = pm4py.discover_petri_net_alpha(log)

    return BaseModel(
        alpha_net,
        alpha_im,
        alpha_fm,
        name=f"Alpha"
    )


def discover_heuristic(log) -> BaseModel:
    heuristic_net = pm4py.discover_heuristics_net(log)
    net, initial, final = pm4py.convert_to_petri_net(heuristic_net)
    return BaseModel(net, initial, final, name="Heuristic")


def discover_imf_best(
    log, thresholds=DEFAULT_THRESHOLDS, folds: int = 5, seed: int = 42
) -> BaseModel:
    cv_scores = {
        float(threshold): _cross_validate_imf(log, threshold, folds, seed)
        for threshold in thresholds
    }
    best = max(cv_scores, key=cv_scores.get)
    model = discover_imf(log, best)
    model.name = f"IMf (najlepszy próg={best:g})"
    model.params["cv_scores"] = cv_scores
    return model


def _cross_validate_imf(log, threshold: float, folds: int, seed: int) -> float:
    cases = log[CASE].unique()
    splitter = KFold(n_splits=folds, shuffle=True, random_state=seed)
    fold_scores = []
    for train_index, test_index in splitter.split(cases):
        train_log = log[log[CASE].isin(cases[train_index])]
        test_log = log[log[CASE].isin(cases[test_index])]
        model = discover_imf(train_log, threshold)
        fold_scores.append(_f1_times_simplicity(model, test_log))
    return float(np.mean(fold_scores))


def _f1_times_simplicity(model: BaseModel, log) -> float:
    scores = score_model(model, log)
    fitness = scores["dopasowanie"]
    precision = scores["precyzja"]
    if fitness + precision == 0:
        return 0.0
    f1 = 2 * fitness * precision / (fitness + precision)
    return scores["prostota"] * f1
