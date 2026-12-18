import pandas as pd
import pm4py


def score_model(model, log) -> dict:
    fit = pm4py.fitness_token_based_replay(log, model.net, model.initial, model.final)
    return {
        "przejścia": len(model.net.transitions),
        "dopasowanie": fit["log_fitness"],
        "pasujące przypadki [%]": fit["percentage_of_fitting_traces"],
        "precyzja": pm4py.precision_token_based_replay(log, model.net, model.initial, model.final),
        "prostota": pm4py.simplicity_petri_net(model.net, model.initial, model.final),
    }


def compare(models: dict, log) -> pd.DataFrame:
    rows = {name: score_model(model, log) for name, model in models.items()}
    return pd.DataFrame.from_dict(rows, orient="index")
