from pipio.core import Vec, Pipeline, call, let, describe
from pipio.core.vectorize import vectorize

@vectorize
def load_data(name: Vec[str], path: str | None = None):
    print(f"Loading {path}/{name}")

p:Pipeline = [
    let(
        entity_names="msdyn_emission",
        jemoeder=load_data
    ),
    call(
        load_data,
        name=("msdyn_emission", "msdyn_scope"),
        convert_to=("df", "dict", "list")
    ) 
]

describe(p)
