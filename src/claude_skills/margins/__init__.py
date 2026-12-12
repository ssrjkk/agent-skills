"""In the Margins SDK for opt-in, measured agent optimization."""
from .context import ContextAdvice, advise_context
from .core import Block, Capabilities, Mode, Plan, plan, scope_key
from .metrics import Gate, Measure, Observation, benefit
from .skills import LoadedSkill, SkillSpec, load_skills
from .state import Checkpoint, LocalState
from .tools import Advice, ToolCall, ToolHistory

__all__ = [
    "Advice", "Block", "Capabilities", "Checkpoint", "ContextAdvice", "Gate", "LoadedSkill", "LocalState",
    "Measure", "Mode", "Observation", "Plan", "SkillSpec", "ToolCall", "ToolHistory",
    "advise_context", "benefit", "load_skills", "plan", "scope_key",
]
