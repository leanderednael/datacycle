import pathlib

DATA_PATH = pathlib.Path("data")


def build_local_data_path(suffix):
    path = DATA_PATH / suffix
    path.parent.mkdir(parents=True, exist_ok=True)
    return path
