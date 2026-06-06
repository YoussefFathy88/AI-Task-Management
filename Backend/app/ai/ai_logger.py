"""
AI Pipeline Logger
==================
Writes structured, human-readable logs to Logs/ai.log for every AI chat
pipeline run.

Log anatomy per request
-----------------------
  STEP 1 · CONTEXT LOADED   — tasks currently in the database
  STEP 2 · PROMPT BUILT     — system prompt + user prompt + compact AiDecision schema
  STEP 3 · LLM RESPONSE     — model name, action chosen, full decision JSON
  STEP 4 · ACTION EXECUTED  — tool called, outcome status, and result payload

Each request is wrapped in a double-line banner that carries a short
request ID and timestamp, making it easy to grep or page through the file.
"""

import json
import logging
import textwrap
import time
import types
import uuid
from contextvars import ContextVar
from datetime import datetime
from enum import Enum
from typing import Any, Literal, Union, get_args, get_origin

from pydantic import BaseModel

from app.ai.schemas import (
    AiActionResult,
    AiDecision,
    TaskCreatePayload,
    TaskDeletePayload,
    TaskListFilterPayload,
    TaskUpdatePayload,
)
from app.models.task import Task

# ---------------------------------------------------------------------------
# Module-level logger — receives a FileHandler from main.py at startup
# ---------------------------------------------------------------------------
_logger = logging.getLogger("taskflow.ai")

# ---------------------------------------------------------------------------
# Per-request context — stores request ID and start time across async calls
# ---------------------------------------------------------------------------
_request_id: ContextVar[str] = ContextVar("_request_id", default="--------")
_request_start: ContextVar[float] = ContextVar("_request_start", default=0.0)

# ---------------------------------------------------------------------------
# Layout constants
# ---------------------------------------------------------------------------
OUTER_W = 80   # full width of outer box borders
INNER_W = 72   # width of nested mini-boxes (inner box, 4 chars inset)


# ---------------------------------------------------------------------------
# Box-drawing primitives
# ---------------------------------------------------------------------------

def _banner(title: str) -> str:
    """Double-line banner (top + bottom), centred title."""
    pad = OUTER_W - len(title)
    left = pad // 2
    right = pad - left
    return (
        f"╔{'═' * OUTER_W}╗\n"
        f"║{' ' * left}{title}{' ' * right}║\n"
        f"╚{'═' * OUTER_W}╝"
    )


def _outer_box(title: str, content_lines: list[str]) -> str:
    """Single-line outer section box."""
    head_label = f"─ {title} "
    border = OUTER_W - len(head_label) - 2  # -2 for ┌ and ┐
    top = f"┌{head_label}{'─' * border}┐"
    bottom = f"└{'─' * OUTER_W}┘"
    body = [f"│  {line:<{OUTER_W - 3}}│" for line in content_lines]
    return "\n".join([top, *body, bottom])


def _inner_box(title: str, lines: list[str]) -> str:
    """Nested mini-box rendered 2 spaces inside the outer box."""
    head_label = f"─ {title} "
    border = INNER_W - len(head_label) - 2
    top = f"  ┌{head_label}{'─' * border}┐"
    bottom = f"  └{'─' * INNER_W}┘"
    body = [f"  │ {line:<{INNER_W - 3}}│" for line in lines]
    return "\n".join([top, *body, bottom])


def _wrap(text: str, indent: str = "  ", width: int = 70) -> list[str]:
    """Word-wrap a multi-line string; return a flat list of display lines."""
    result: list[str] = []
    for paragraph in text.splitlines():
        if not paragraph.strip():
            result.append("")
            continue
        for line in textwrap.wrap(paragraph, width=width - len(indent)) or [""]:
            result.append(f"{indent}{line}")
    return result


def _json_lines(data: Any) -> list[str]:
    return json.dumps(data, indent=2, default=str).splitlines()


def _type_label(annotation: Any) -> str:
    """Render a Python type annotation as a short, human-readable label."""
    if annotation is type(None):
        return "null"
    origin = get_origin(annotation)
    if origin is Union or isinstance(annotation, types.UnionType):
        parts = [_type_label(a) for a in get_args(annotation)]
        return " | ".join(dict.fromkeys(parts))  # preserve order, drop dupes
    if origin is list:
        return f"list[{_type_label(get_args(annotation)[0])}]"
    if origin is Literal:
        return " | ".join(repr(v) if isinstance(v, str) else str(v) for v in get_args(annotation))
    if isinstance(annotation, type) and issubclass(annotation, Enum):
        return " | ".join(m.value for m in annotation)
    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        return annotation.__name__
    if hasattr(annotation, "__name__"):
        return annotation.__name__
    return str(annotation).removeprefix("typing.")


def _field_constraints(field_info: Any) -> str:
    """Extract min/max/enum hints from Pydantic Field metadata."""
    hints: list[str] = []
    for meta in field_info.metadata:
        if hasattr(meta, "ge") and meta.ge is not None:
            hints.append(f"≥{meta.ge}")
        if hasattr(meta, "le") and meta.le is not None:
            hints.append(f"≤{meta.le}")
        if hasattr(meta, "min_length") and meta.min_length is not None:
            hints.append(f"len≥{meta.min_length}")
        if hasattr(meta, "max_length") and meta.max_length is not None:
            hints.append(f"len≤{meta.max_length}")
    return f" ({', '.join(hints)})" if hints else ""


def _model_field_line(name: str, field_info: Any, *, required_marker: bool = True) -> str:
    label = _type_label(field_info.annotation)
    constraints = _field_constraints(field_info)
    marker = "*" if required_marker and field_info.is_required() else "?"
    return f"    {name}{marker} : {label}{constraints}"


def _payload_block(title: str, model: type[BaseModel]) -> list[str]:
    lines = [f"  {title}?"]
    lines += [
        _model_field_line(name, info)
        for name, info in model.model_fields.items()
    ]
    return lines


def _compact_schema_lines() -> list[str]:
    """
    Presentation-friendly summary of AiDecision instead of the full JSON Schema.
    """
    action_field = AiDecision.model_fields["action"]
    lines = [
        "Model : AiDecision  (OpenAI structured output)",
        "",
        _model_field_line("assistant_message", AiDecision.model_fields["assistant_message"]),
        _model_field_line("action", action_field),
        "",
        "  Payload — exactly one field matches action:",
        *_payload_block("create_task", TaskCreatePayload),
        "",
        *_payload_block("list_tasks", TaskListFilterPayload),
        "",
        *_payload_block("update_task", TaskUpdatePayload),
        "",
        *_payload_block("delete_task", TaskDeletePayload),
    ]
    return lines


# ---------------------------------------------------------------------------
# Public API  — called by the orchestrator at each pipeline step
# ---------------------------------------------------------------------------

def start_request(user_message: str) -> str:
    """
    Open a new request block.  Stores request ID in a context variable so
    every subsequent log call in this request carries the same ID.

    Returns the request ID string.
    """
    req_id = uuid.uuid4().hex[:8]
    _request_id.set(req_id)
    _request_start.set(time.monotonic())

    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
    title = f"AI CHAT REQUEST  ·  req_id={req_id}  ·  {ts}"
    _logger.info("\n%s", _banner(title))
    _logger.info("  User Message : %r\n", user_message)
    return req_id


def log_step1_context(tasks: list[Task]) -> None:
    """
    STEP 1 — Log every task currently in the database.

    Renders a compact table so you can see what context the AI received.
    """
    lines: list[str] = [f"Tasks in DB : {len(tasks)} task(s)", ""]

    if tasks:
        col_id    = 4
        col_title = 28
        col_st    = 8
        col_pri   = 3
        header = (
            f"{'ID':>{col_id}}  │ "
            f"{'Title':<{col_title}} │ "
            f"{'Status':<{col_st}} │ "
            f"{'Pri':>{col_pri}} │ "
            f"Created"
        )
        sep = (
            f"{'─' * col_id}──┼─"
            f"{'─' * col_title}─┼─"
            f"{'─' * col_st}─┼─"
            f"{'─' * col_pri}─┼─"
            f"{'─' * 12}"
        )
        lines += [header, sep]
        for t in tasks:
            created = t.created_at.strftime("%Y-%m-%d") if t.created_at else "—"
            lines.append(
                f"{t.id:>{col_id}}  │ "
                f"{t.title[:col_title]:<{col_title}} │ "
                f"{t.status:<{col_st}} │ "
                f"{t.priority:>{col_pri}} │ "
                f"{created}"
            )
    else:
        lines.append("  (no tasks yet)")

    _logger.info("%s\n", _outer_box("STEP 1 · CONTEXT LOADED", lines))


def log_step2_prompt(system_prompt: str, user_prompt: str) -> None:
    """
    STEP 2 — Log the fully assembled prompts and the AiDecision JSON schema.

    Three nested sub-boxes are embedded inside the STEP 2 outer box:
      • SYSTEM PROMPT   — static instructions sent on every call
      • USER PROMPT     — runtime context (task list + user message)
      • OUTPUT SCHEMA   — the Pydantic model OpenAI must conform to
    """
    # System prompt sub-box
    sys_box = _inner_box("SYSTEM PROMPT", _wrap(system_prompt))

    # User prompt sub-box
    usr_box = _inner_box("USER PROMPT", _wrap(user_prompt))

    # Schema sub-box — compact summary for presentation (not full JSON Schema)
    sch_box = _inner_box(
        "OUTPUT SCHEMA  (AiDecision)",
        _compact_schema_lines(),
    )

    combined = (
        sys_box.splitlines()
        + [""]
        + usr_box.splitlines()
        + [""]
        + sch_box.splitlines()
    )
    _logger.info("%s\n", _outer_box("STEP 2 · PROMPT BUILT", combined))


def log_step3_llm(decision: AiDecision, model: str) -> None:
    """
    STEP 3 — Log the raw structured response returned by the LLM.

    Shows the model name, the chosen action, the assistant reply, and the
    complete decision JSON for full transparency.
    """
    decision_data = json.loads(decision.model_dump_json())
    lines = [
        f"Model  : {model}",
        f"Action : {decision.action.value}",
        f"Reply  : {decision.assistant_message!r}",
        "",
        "Full Decision:",
        *_json_lines(decision_data),
    ]
    _logger.info("%s\n", _outer_box("STEP 3 · LLM RESPONSE", lines))


def log_step4_action(result: AiActionResult) -> None:
    """
    STEP 4 — Log what the tool executed and what it returned.

    The relevant task payload (created / updated / deleted / listed) is
    printed as JSON beneath the summary line so you can inspect the exact
    DB state after the action.
    """
    status_icon = "✓" if result.status == "completed" else "✗"
    lines = [
        f"Tool   : {result.action.value}",
        f"Status : {status_icon} {result.status}",
        f"Summary: {result.summary}",
    ]

    # Pick the most relevant payload to display
    if result.created_task:
        payload_label = "Created Task"
        payload_data = result.created_task.model_dump()
    elif result.updated_task:
        payload_label = "Updated Task"
        payload_data = result.updated_task.model_dump()
    elif result.deleted_task:
        payload_label = "Deleted Task"
        payload_data = result.deleted_task.model_dump()
    elif result.tasks:
        payload_label = f"Listed Tasks  ({len(result.tasks)} item(s))"
        payload_data = [t.model_dump() for t in result.tasks]
    else:
        payload_label = None
        payload_data = None

    if payload_label and payload_data is not None:
        lines += ["", f"{payload_label}:", *_json_lines(payload_data)]

    _logger.info("%s\n", _outer_box("STEP 4 · ACTION EXECUTED", lines))


def end_request(req_id: str) -> None:
    """Close the request block with elapsed time in the banner."""
    elapsed = time.monotonic() - _request_start.get()
    title = f"✓ REQUEST COMPLETE  ·  elapsed: {elapsed:.3f}s  ·  req_id={req_id}"
    _logger.info("%s\n", _banner(title))


def log_pipeline_error(step: str, exc: Exception) -> None:
    """Log an unhandled exception that aborted the pipeline."""
    lines = [
        f"Exception : {type(exc).__name__}",
        f"Message   : {exc}",
    ]
    _logger.error("%s\n", _outer_box(f"PIPELINE ERROR  in  {step}", lines))
