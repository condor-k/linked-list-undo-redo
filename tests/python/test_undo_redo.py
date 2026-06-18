"""
Comprehensive tests for the UndoRedoManager.

Run with::

    python -m pytest tests/python/ -v
"""

from __future__ import annotations

import pytest

from src.python.undo_redo import Action, ActionType, Node, UndoRedoManager


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_action(
    action_type: ActionType = ActionType.INSERT,
    data: object = None,
    timestamp: float = 0.0,
) -> Action:
    """Shorthand factory for test actions."""
    return Action(action_type=action_type, data=data, timestamp=timestamp)


# ---------------------------------------------------------------------------
# Basic execute tests
# ---------------------------------------------------------------------------

class TestExecute:
    """Tests for UndoRedoManager.execute()."""

    def test_execute_single_action(self) -> None:
        mgr = UndoRedoManager()
        action = _make_action(data="a")
        mgr.execute(action)

        assert mgr.size == 1
        assert mgr.get_current() is action

    def test_execute_multiple_actions(self) -> None:
        mgr = UndoRedoManager()
        actions = [_make_action(data=i) for i in range(5)]
        for a in actions:
            mgr.execute(a)

        assert mgr.size == 5
        assert mgr.get_current() is actions[-1]
        assert mgr.get_history() == actions


# ---------------------------------------------------------------------------
# Undo tests
# ---------------------------------------------------------------------------

class TestUndo:
    """Tests for UndoRedoManager.undo()."""

    def test_undo_single(self) -> None:
        mgr = UndoRedoManager()
        action = _make_action(data="a")
        mgr.execute(action)

        undone = mgr.undo()
        assert undone is action
        assert mgr.get_current() is None
        assert mgr.can_undo() is False

    def test_undo_multiple(self) -> None:
        mgr = UndoRedoManager()
        a1 = _make_action(data="a1")
        a2 = _make_action(data="a2")
        a3 = _make_action(data="a3")
        mgr.execute(a1)
        mgr.execute(a2)
        mgr.execute(a3)

        assert mgr.undo() is a3
        assert mgr.get_current() is a2
        assert mgr.undo() is a2
        assert mgr.get_current() is a1
        assert mgr.undo() is a1
        assert mgr.get_current() is None

    def test_undo_when_empty(self) -> None:
        mgr = UndoRedoManager()
        assert mgr.undo() is None

    def test_undo_when_already_fully_undone(self) -> None:
        mgr = UndoRedoManager()
        mgr.execute(_make_action(data="x"))
        mgr.undo()
        assert mgr.undo() is None


# ---------------------------------------------------------------------------
# Redo tests
# ---------------------------------------------------------------------------

class TestRedo:
    """Tests for UndoRedoManager.redo()."""

    def test_redo_single(self) -> None:
        mgr = UndoRedoManager()
        action = _make_action(data="a")
        mgr.execute(action)
        mgr.undo()

        redone = mgr.redo()
        assert redone is action
        assert mgr.get_current() is action

    def test_redo_multiple(self) -> None:
        mgr = UndoRedoManager()
        a1 = _make_action(data="a1")
        a2 = _make_action(data="a2")
        a3 = _make_action(data="a3")
        mgr.execute(a1)
        mgr.execute(a2)
        mgr.execute(a3)
        mgr.undo()
        mgr.undo()
        mgr.undo()

        assert mgr.redo() is a1
        assert mgr.redo() is a2
        assert mgr.redo() is a3

    def test_redo_when_at_end(self) -> None:
        mgr = UndoRedoManager()
        mgr.execute(_make_action(data="a"))
        assert mgr.redo() is None

    def test_redo_on_empty_manager(self) -> None:
        mgr = UndoRedoManager()
        assert mgr.redo() is None


# ---------------------------------------------------------------------------
# Undo-then-execute truncation
# ---------------------------------------------------------------------------

class TestTruncation:
    """Executing after undo must discard the old redo branch."""

    def test_undo_then_execute_truncates(self) -> None:
        mgr = UndoRedoManager()
        a1 = _make_action(data="a1")
        a2 = _make_action(data="a2")
        a3 = _make_action(data="a3")
        mgr.execute(a1)
        mgr.execute(a2)
        mgr.execute(a3)

        mgr.undo()  # current → a2
        mgr.undo()  # current → a1

        new_action = _make_action(data="new")
        mgr.execute(new_action)

        # Only a1 and new_action should remain.
        assert mgr.size == 2
        assert mgr.get_history() == [a1, new_action]
        assert mgr.can_redo() is False

    def test_undo_all_then_execute_replaces_everything(self) -> None:
        mgr = UndoRedoManager()
        mgr.execute(_make_action(data="a1"))
        mgr.execute(_make_action(data="a2"))
        mgr.undo()
        mgr.undo()

        new_action = _make_action(data="fresh")
        mgr.execute(new_action)

        assert mgr.size == 1
        assert mgr.get_history() == [new_action]


# ---------------------------------------------------------------------------
# can_undo / can_redo
# ---------------------------------------------------------------------------

class TestCanUndoRedo:
    """Tests for the boolean query helpers."""

    def test_can_undo_can_redo(self) -> None:
        mgr = UndoRedoManager()

        # Empty state.
        assert mgr.can_undo() is False
        assert mgr.can_redo() is False

        mgr.execute(_make_action(data="x"))
        assert mgr.can_undo() is True
        assert mgr.can_redo() is False

        mgr.undo()
        assert mgr.can_undo() is False
        assert mgr.can_redo() is True

        mgr.redo()
        assert mgr.can_undo() is True
        assert mgr.can_redo() is False


# ---------------------------------------------------------------------------
# get_history
# ---------------------------------------------------------------------------

class TestGetHistory:
    """Tests for get_history()."""

    def test_get_history(self) -> None:
        mgr = UndoRedoManager()
        actions = [_make_action(data=i) for i in range(4)]
        for a in actions:
            mgr.execute(a)

        assert mgr.get_history() == actions

    def test_get_history_after_undo(self) -> None:
        """Undoing does NOT remove nodes — they remain in the list."""
        mgr = UndoRedoManager()
        a1 = _make_action(data="a1")
        a2 = _make_action(data="a2")
        mgr.execute(a1)
        mgr.execute(a2)
        mgr.undo()

        # Both actions are still in the list; current just moved.
        assert mgr.get_history() == [a1, a2]

    def test_get_history_empty(self) -> None:
        mgr = UndoRedoManager()
        assert mgr.get_history() == []


# ---------------------------------------------------------------------------
# clear
# ---------------------------------------------------------------------------

class TestClear:
    """Tests for clear()."""

    def test_clear(self) -> None:
        mgr = UndoRedoManager()
        for i in range(5):
            mgr.execute(_make_action(data=i))
        mgr.clear()

        assert mgr.size == 0
        assert mgr.get_history() == []
        assert mgr.get_current() is None
        assert mgr.can_undo() is False
        assert mgr.can_redo() is False


# ---------------------------------------------------------------------------
# max_history_size
# ---------------------------------------------------------------------------

class TestMaxHistorySize:
    """Tests for the optional history size limit."""

    def test_max_history_size(self) -> None:
        mgr = UndoRedoManager(max_size=3)
        actions = [_make_action(data=i) for i in range(5)]
        for a in actions:
            mgr.execute(a)

        # Only the 3 most recent actions should be retained.
        assert mgr.size == 3
        assert mgr.get_history() == actions[2:]

    def test_max_history_size_of_one(self) -> None:
        mgr = UndoRedoManager(max_size=1)
        a1 = _make_action(data="a")
        a2 = _make_action(data="b")
        mgr.execute(a1)
        mgr.execute(a2)

        assert mgr.size == 1
        assert mgr.get_history() == [a2]

    def test_invalid_max_size_raises(self) -> None:
        with pytest.raises(ValueError):
            UndoRedoManager(max_size=0)
        with pytest.raises(ValueError):
            UndoRedoManager(max_size=-5)


# ---------------------------------------------------------------------------
# Complex sequence
# ---------------------------------------------------------------------------

class TestComplexSequence:
    """End-to-end scenario mixing many operations."""

    def test_complex_sequence(self) -> None:
        mgr = UndoRedoManager()

        a1 = _make_action(ActionType.INSERT, "ins1")
        a2 = _make_action(ActionType.INSERT, "ins2")
        a3 = _make_action(ActionType.DELETE, "del1")
        a4 = _make_action(ActionType.REPLACE, "rep1")
        a5 = _make_action(ActionType.INSERT, "ins3")

        mgr.execute(a1)
        mgr.execute(a2)
        mgr.execute(a3)
        mgr.execute(a4)

        assert mgr.size == 4
        assert mgr.get_current() is a4

        # Undo twice → current = a2
        mgr.undo()
        mgr.undo()
        assert mgr.get_current() is a2

        # Execute new action → truncates a3, a4
        mgr.execute(a5)
        assert mgr.size == 3
        assert mgr.get_history() == [a1, a2, a5]

        # Undo back to start
        mgr.undo()
        mgr.undo()
        mgr.undo()
        assert mgr.get_current() is None
        assert mgr.can_undo() is False
        assert mgr.can_redo() is True

        # Redo all
        mgr.redo()
        mgr.redo()
        mgr.redo()
        assert mgr.get_current() is a5
        assert mgr.can_redo() is False

    def test_alternating_undo_redo(self) -> None:
        mgr = UndoRedoManager()
        a1 = _make_action(data="a1")
        a2 = _make_action(data="a2")
        mgr.execute(a1)
        mgr.execute(a2)

        # Zigzag back and forth.
        assert mgr.undo() is a2
        assert mgr.redo() is a2
        assert mgr.undo() is a2
        assert mgr.undo() is a1
        assert mgr.redo() is a1
        assert mgr.redo() is a2


# ---------------------------------------------------------------------------
# Node repr
# ---------------------------------------------------------------------------

class TestNodeRepr:
    """Verify Node and Action string representations."""

    def test_node_repr(self) -> None:
        action = _make_action(data="test")
        node = Node(action)
        assert "INSERT" in repr(node)

    def test_action_str(self) -> None:
        action = _make_action(data={"key": "val"})
        assert "INSERT" in str(action)
        assert "key" in str(action)

    def test_manager_str(self) -> None:
        mgr = UndoRedoManager()
        mgr.execute(_make_action(data="hello"))
        output = str(mgr)
        assert "current" in output
        assert "hello" in output

    def test_manager_str_empty(self) -> None:
        mgr = UndoRedoManager()
        assert "(empty)" in str(mgr)
