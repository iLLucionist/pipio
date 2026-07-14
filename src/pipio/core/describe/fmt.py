from dataclasses import dataclass

@dataclass(frozen=True)
class DescribeFmt:
    indent: int
    ipad: int
    explain: bool
    colon: str = ": "
    pipe: str = "| "

    def pad(self, level: int) -> str:
        return " " * level * self.indent

DEFAULT_DESCRIBE_FMT = DescribeFmt(
    indent = 2,
    ipad = 4,
    explain = True
)

