"""
Task Service
============
Pure database operations for tasks.
No HTTP, no auth — just the CRUD logic that both the REST router and the AI
tool layer call into.
"""

import re
from dataclasses import dataclass, field

from sqlalchemy.orm import Session

from app.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate


# ---------------------------------------------------------------------------
# Resolution helper types
# ---------------------------------------------------------------------------

@dataclass
class TaskResolutionResult:
    """Outcome of trying to find a single task by a potentially fuzzy reference."""
    task: Task | None
    matches: list[Task] = field(default_factory=list)
    # "resolved" | "ambiguous" | "not_found"
    status: str = "not_found"


# ---------------------------------------------------------------------------
# Internal text-matching helpers
# ---------------------------------------------------------------------------

def _normalize(value: str) -> str:
    """Lower-case and strip punctuation so title comparisons are forgiving."""
    text = value.casefold().strip()
    text = text.strip("\"'`()[]{}.,:;!?")
    text = text.replace("&", " and ").replace("-", " ")
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _candidate_texts(title: str | None, reference: str | None) -> list[str]:
    """Build a de-duplicated list of normalized search strings from the inputs."""
    candidates: list[str] = []
    for raw in (title, reference):
        if not raw:
            continue
        norm = _normalize(raw)
        if norm:
            candidates.append(norm)
        # Also try stripping "task #N" prefixes so "task fix login" → "fix login".
        stripped = re.sub(r"^task\s+#?\s*", "", norm).strip()
        if stripped and stripped != norm:
            candidates.append(stripped)
    return list(dict.fromkeys(candidates))  # preserve order, remove dupes


def _candidate_ids(task_id: int | None, title: str | None, reference: str | None) -> list[int]:
    """Extract every integer that looks like a task ID from the inputs."""
    ids: list[int] = []
    if task_id is not None:
        ids.append(task_id)
    for raw in (reference, title):
        if not raw:
            continue
        for m in re.findall(r"(?:^|(?<=\s)|#)(\d+)(?=$|\s)", raw):
            ids.append(int(m))
        for m in re.findall(r"\btask\s*#?\s*(\d+)\b", raw, flags=re.IGNORECASE):
            ids.append(int(m))
    return list(dict.fromkeys(ids))


# ---------------------------------------------------------------------------
# CRUD operations
# ---------------------------------------------------------------------------

def create_task(db: Session, payload: TaskCreate) -> Task:
    task = Task(**payload.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def list_tasks(
    db: Session,
    status: str | None = None,
    limit: int = 20,
    offset: int = 0,
) -> list[Task]:
    q = db.query(Task)
    if status:
        q = q.filter(Task.status == status)
    return q.order_by(Task.id.desc()).limit(limit).offset(offset).all()


def get_task(db: Session, task_id: int) -> Task | None:
    return db.get(Task, task_id)


def update_task(db: Session, task: Task, payload: TaskUpdate) -> Task:
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(task, key, value)
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task: Task) -> None:
    db.delete(task)
    db.commit()


# ---------------------------------------------------------------------------
# Fuzzy task resolution (used by the AI layer)
# ---------------------------------------------------------------------------

def resolve_task(
    db: Session,
    task_id: int | None = None,
    task_title: str | None = None,
    reference: str | None = None,
) -> TaskResolutionResult:
    """
    Try to identify a single task from a potentially imprecise reference.

    Resolution order:
    1. Exact ID match — fastest, unambiguous.
    2. Exact title match (normalised) — handles minor punctuation differences.
    3. Partial title match — substring in either direction.

    Returns TaskResolutionResult with status:
    - "resolved"   → exactly one task found, stored in .task
    - "ambiguous"  → multiple candidates, stored in .matches
    - "not_found"  → nothing matched
    """
    # Step 1: try numeric IDs first (most reliable).
    for candidate_id in _candidate_ids(task_id, task_title, reference):
        task = get_task(db, candidate_id)
        if task is not None:
            return TaskResolutionResult(task=task, matches=[task], status="resolved")

    # Step 2 & 3: text matching — load all tasks once.
    all_tasks = db.query(Task).order_by(Task.id.desc()).all()
    candidates = _candidate_texts(task_title, reference)
    if not candidates:
        return TaskResolutionResult(task=None, matches=[], status="not_found")

    normalized_titles = {t.id: _normalize(t.title) for t in all_tasks}

    # Step 2: exact normalised match.
    exact: list[Task] = []
    for candidate in candidates:
        hits = [t for t in all_tasks if normalized_titles[t.id] == candidate]
        if len(hits) == 1:
            return TaskResolutionResult(task=hits[0], matches=hits, status="resolved")
        exact.extend(hits)

    if exact:
        deduped = list({t.id: t for t in exact}.values())
        return TaskResolutionResult(task=None, matches=deduped, status="ambiguous")

    # Step 3: partial/substring match.
    partial: list[Task] = []
    for candidate in candidates:
        if len(candidate) < 3:
            continue
        hits = [
            t for t in all_tasks
            if candidate in normalized_titles[t.id] or normalized_titles[t.id] in candidate
        ]
        if len(hits) == 1:
            return TaskResolutionResult(task=hits[0], matches=hits, status="resolved")
        partial.extend(hits)

    if partial:
        deduped = list({t.id: t for t in partial}.values())
        return TaskResolutionResult(task=None, matches=deduped, status="ambiguous")

    return TaskResolutionResult(task=None, matches=[], status="not_found")
