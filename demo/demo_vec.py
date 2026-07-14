from pipio.core import Vec, Pipeline, call, let, describe

def load_data(name: Vec[str], path: str | None = None):
    print(f"Loading {path}/{name}")

p:Pipeline = [
    let(
        entity_names=("msdyn_emission", "msdyn_scope")
    ),
    call(
        load_data,
        name=("msdyn_emission", "msdyn_scope"),
        convert_to=("df", "dict", "list")
    ) 
]

describe(p)

load_data(["x", "b"])
