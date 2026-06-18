"""
Advanced Patterns — Undo/Redo Manager.

Demonstrates:
  1. Batch operations (grouping multiple actions as one undoable unit)
  2. History branching awareness
  3. Custom action types
  4. History size limiting

Run:  python examples/advanced_patterns.py
"""

from __future__ import annotations

import sys
import os
from dataclasses import dataclass, field
from typing import List

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.python.undo_redo import Action, ActionType, UndoRedoManager


# =========================================================================
# Pattern 1: Batch Operations
# =========================================================================

class BatchUndoRedoManager:
    """Wraps an UndoRedoManager to support grouped (batch) actions.

    A batch bundles several fine-grained actions into a single undoable
    unit.  Calling ``undo()`` reverses the entire batch at once.

    Usage::

        batch_mgr = BatchUndoRedoManager()
        batch_mgr.begin_batch("format paragraph")
        batch_mgr.execute(action1)
        batch_mgr.execute(action2)
        batch_mgr.end_batch()
        batch_mgr.undo()  # undoes both action1 and action2
    """

    def __init__(self, max_size: int | None = None) -> None:
        self._manager = UndoRedoManager(max_size=max_size)
        self._batch_buffer: list[Action] = []
        self._batch_label: str | None = None

    def begin_batch(self, label: str = "batch") -> None:
        """Start collecting actions into a batch."""
        if self._batch_label is not None:
            raise RuntimeError("A batch is already open")
        self._batch_label = label
        self._batch_buffer = []

    def end_batch(self) -> None:
        """Commit the open batch as a single composite action."""
        if self._batch_label is None:
            raise RuntimeError("No batch is open")

        composite = Action(
            action_type=ActionType.CUSTOM,
            data={
                "label": self._batch_label,
                "children": self._batch_buffer,
            },
        )
        self._manager.execute(composite)
        self._batch_label = None
        self._batch_buffer = []

    def execute(self, action: Action) -> None:
        """Execute an action.  If a batch is open, buffer it instead."""
        if self._batch_label is not None:
            self._batch_buffer.append(action)
        else:
            self._manager.execute(action)

    def undo(self) -> Action | None:
        """Undo the last action or batch."""
        return self._manager.undo()

    def redo(self) -> Action | None:
        """Redo the next action or batch."""
        return self._manager.redo()

    @property
    def size(self) -> int:
        return self._manager.size

    def get_history(self) -> List[Action]:
        return self._manager.get_history()


def demo_batch_operations() -> None:
    """Demonstrate batch (grouped) undo/redo."""
    print("=" * 60)
    print("  Pattern 1: Batch Operations")
    print("=" * 60)

    mgr = BatchUndoRedoManager()

    # Individual actions.
    mgr.execute(Action(ActionType.INSERT, "Type 'A'"))
    mgr.execute(Action(ActionType.INSERT, "Type 'B'"))

    # Batch: two actions counted as one.
    mgr.begin_batch("format-paragraph")
    mgr.execute(Action(ActionType.FORMAT, "Bold selection"))
    mgr.execute(Action(ActionType.FORMAT, "Italicise selection"))
    mgr.end_batch()

    print(f"  History has {mgr.size} entries (2 individual + 1 batch)")

    undone = mgr.undo()
    print(f"  Undone batch: {undone}")
    print(f"  History size after undo: {mgr.size} (batch still in list)")
    print()


# =========================================================================
# Pattern 2: History Branching Awareness
# =========================================================================

def demo_branching_awareness() -> None:
    """Show what happens to the redo branch after a new action."""
    print("=" * 60)
    print("  Pattern 2: History Branching Awareness")
    print("=" * 60)

    mgr = UndoRedoManager()
    a = Action(ActionType.INSERT, "action-A")
    b = Action(ActionType.INSERT, "action-B")
    c = Action(ActionType.INSERT, "action-C")
    mgr.execute(a)
    mgr.execute(b)
    mgr.execute(c)

    print(f"  Executed A, B, C.  History: {[str(x) for x in mgr.get_history()]}")

    mgr.undo()  # current → B
    mgr.undo()  # current → A
    print(f"  After 2 undos, current = {mgr.get_current()}")
    print(f"  can_redo = {mgr.can_redo()}")

    d = Action(ActionType.INSERT, "action-D")
    mgr.execute(d)
    print(f"  Executed D.  History: {[str(x) for x in mgr.get_history()]}")
    print(f"  can_redo = {mgr.can_redo()}  (B and C are gone)")
    print()


# =========================================================================
# Pattern 3: Custom Action Types
# =========================================================================

@dataclass
class DrawCommand:
    """Example domain object used as action data."""
    shape: str
    x: int
    y: int
    color: str = "black"


def demo_custom_action_types() -> None:
    """Use rich domain objects as action data."""
    print("=" * 60)
    print("  Pattern 3: Custom Action Types")
    print("=" * 60)

    mgr = UndoRedoManager()

    cmds = [
        DrawCommand("circle", 10, 20, "red"),
        DrawCommand("rectangle", 30, 40, "blue"),
        DrawCommand("line", 0, 0, "green"),
    ]

    for cmd in cmds:
        mgr.execute(Action(ActionType.CUSTOM, cmd))
        print(f"  Drew: {cmd}")

    # Undo the last drawing.
    undone = mgr.undo()
    if undone:
        print(f"  Undone drawing: {undone.data}")
    print()


# =========================================================================
# Pattern 4: History Size Limiting
# =========================================================================

def demo_size_limiting() -> None:
    """Cap the history to a fixed number of entries."""
    print("=" * 60)
    print("  Pattern 4: History Size Limiting")
    print("=" * 60)

    mgr = UndoRedoManager(max_size=3)

    for i in range(1, 7):
        mgr.execute(Action(ActionType.INSERT, f"keystroke-{i}"))
        surviving = [a.data for a in mgr.get_history()]
        print(f"  After keystroke {i}: size={mgr.size}, history={surviving}")

    print("  Only the 3 most recent keystrokes are kept.")
    print()


# =========================================================================
# Main
# =========================================================================

def main() -> None:
    print()
    print("╔══════════════════════════════════════════════════════════╗")
    print("║   Advanced Undo/Redo Patterns                          ║")
    print("╚══════════════════════════════════════════════════════════╝")
    print()

    demo_batch_operations()
    demo_branching_awareness()
    demo_custom_action_types()
    demo_size_limiting()

    print("Done!")


if __name__ == "__main__":
    main()
