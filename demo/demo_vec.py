from pipio.core import (
    Vec, Pipeline, ref,
    let, call,
    describe
)


def load_config(filename:str = "config.yml"):
    print(f"Loading config {filename}")
    pass


p:Pipeline = [
    let(
        config=call(load_config, filename="the_config.yml")
    ),
    call(load_config, filename="the_config.yml"),
]

describe(p)

# a = ref("a")
# b = ref("b")
# print(b.wwirstitem[a.name[5]])

# condition = (ref("a") > ref("b")) > ref("b")
# print(condition)
