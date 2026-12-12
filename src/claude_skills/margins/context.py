"""Context advice from actual host accounting, not an approximate tokenizer."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from .state import Checkpoint


@dataclass(frozen=True)
class ContextAdvice:
    action: str
    checkpoint: str | None = None


def advise_context(*, used_tokens: int, limit_tokens: int, reserved_tokens: int,
                   native_compaction: bool, approved_checkpoint: Checkpoint | None = None,
                   count_tokens: Callable[[str], int] | None = None) -> ContextAdvice:
    """Return a complete checkpoint for a *new* session when history no longer fits.

    The host must reserve tokens for the user message, policy, tools, and output.
    Never injects a checkpoint into the existing prefix or drops individual messages.
    """
    if used_tokens < 0 or limit_tokens <= 0 or not 0 <= reserved_tokens < limit_tokens:
        raise ValueError("invalid context budgets")
    available = limit_tokens - reserved_tokens
    if used_tokens <= available:
        return ContextAdvice("keep")
    if native_compaction:
        return ContextAdvice("native")
    if approved_checkpoint is not None and count_tokens is not None:
        lines = [approved_checkpoint.goal]
        for header, items in (("Decisions", approved_checkpoint.decisions),
                              ("Next steps", approved_checkpoint.next_steps),
                              ("References", approved_checkpoint.references)):
            if items:
                lines.extend([header, *[f"- {value}" for value in items]])
        data = "\n".join(lines)
        measured = count_tokens(data)
        if 0 < measured <= available:
            return ContextAdvice("review-new-session", data)
    return ContextAdvice("request-context-review")
