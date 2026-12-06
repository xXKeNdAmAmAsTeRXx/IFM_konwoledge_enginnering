from Radon.models.house import DataPurpose, HouseData


def require_train_data(data: HouseData) -> None:
    """Call first in every fitting function: test.csv must never be used for learning."""
    if data.purpose is not DataPurpose.Train:
        raise ValueError(
            f"dane o przeznaczeniu {data.purpose.name} nie mogą służyć do uczenia "
            "ani wyboru modelu (test.csv tylko do końcowej oceny)"
        )
