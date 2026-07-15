from dataclasses import dataclass

@dataclass(frozen=True)
class DescribeFmt:
    indent: int = 4
    ipad: int = 4
    hanging: int = 2
    explain: bool = True
    colon: str = ": "
    pipe: str = "| "
    space: str = " "
    separator: str = " "
    prefix: str = " "

    def pad(self, level: int) -> str:
        return self.prefix * level * self.indent

    def padi(self) -> str:
        return self.prefix * self.ipad * 1

DEFAULT_DESCRIBE_FMT = DescribeFmt(
    indent = 4,
    ipad = 4,
    hanging = 2,
    explain = True
)

