from dataclasses import dataclass

@dataclass(frozen=True)
class DescribeFmt:
    indent: int
    ipad: int
    explain: bool
    colon: str = ": "
    pipe: str = "| "
    space: str = " "
    separator: str = " "
    prefix: str = " "

    def pad(self, level: int) -> str:
        return self.prefix * level * self.indent

DEFAULT_DESCRIBE_FMT = DescribeFmt(
    indent = 4,
    ipad = 4,
    explain = True
)

