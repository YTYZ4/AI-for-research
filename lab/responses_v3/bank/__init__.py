"""第三版候选题库的题面、参考解和修订说明。"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Variant:
    task: str
    facts: dict[str, str | int]
    reference: str
    reason: str
    expected: tuple[str, ...] | None = None
    missing: str | None = None
    conflict: str | None = None
