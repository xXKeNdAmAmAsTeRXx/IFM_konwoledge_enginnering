import pandas as pd
import pm4py


def score_model(model, log) -> dict:
    fit = pm4py.fitness_token_based_replay(log, model.net, model.initial, model.final)
    fitness = fit["log_fitness"]
    precision = pm4py.precision_token_based_replay(log, model.net, model.initial, model.final)
    simplicity = pm4py.simplicity_petri_net(model.net, model.initial, model.final)

    return {
        "przejścia": len(model.net.transitions),
        "dopasowanie": fitness,
        "pasujące przypadki [%]": fit["percentage_of_fitting_traces"],
        "precyzja": precision,
        "prostota": simplicity,
        "f1 (średnia harmoniczna)": fitness * precision / (fitness + precision),
    }


def compare(models: dict, log) -> pd.DataFrame:
    rows = {name: score_model(model, log) for name, model in models.items()}
    return pd.DataFrame.from_dict(rows, orient="index")
