"""Small shared Markdown line scanner for portable advisory tools."""
import re
from collections.abc import Iterator

_FENCE = re.compile(r"^\s{0,3}(`{3,}|~{3,})(.*)$")


def visible_lines(text: str, include_fences: tuple[str, ...] = ()) -> Iterator[str]:
    """Yield lines outside fenced code blocks (not a full Markdown parser)."""
    fence = None
    included = False
    for line in text.splitlines():
        match = _FENCE.match(line)
        if match:
            marker, tail = match.groups()
            if fence is None:
                fence = marker
                included = tail.strip().lower() in include_fences
                continue
            if (marker[0] == fence[0] and len(marker) >= len(fence)
                    and not tail.strip()):
                fence = None
                included = False
                continue
        if fence is None or included:
            yield line
