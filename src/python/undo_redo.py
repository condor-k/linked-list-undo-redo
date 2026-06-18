"""
Undo/Redo Manager using a Doubly Linked List.

This module provides a history-tracking system built on a doubly linked list
data structure.  Each executed action becomes a node in the list.  A "current"
pointer tracks the user's position so that moving backward (undo) and forward
(redo) is O(1).  Executing a new action after an undo discards the old future
branch, mirroring how most editors behave.

Typical usage:

    >>> manager = UndoRedoManager()
    >>> manager.execute(Action(ActionType.INSERT, {"text": "hello"}))
    >>> manager.undo()
    Action(...)
    >>> manager.redo()
    Action(...)
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any, List, Optional


# ---------------------------------------------------------------------------
# Action type enumeration
# ---------------------------------------------------------------------------

class ActionType(Enum):
    """Enumeration of supported action types."""

    INSERT = auto()
    DELETE = auto()
    REPLACE = auto()
    FORMAT = auto()
    CUSTOM = auto()


# ---------------------------------------------------------------------------
# Action dataclass
# ---------------------------------------------------------------------------

@dataclass
class Action:
    """Represents a single undoable/redoable command.

    Attributes:
        action_type: The kind of operation performed.
        data: Arbitrary payload describing *what* was changed.
        timestamp: Unix timestamp of when the action was created.
            Defaults to the current time.
    """

    action_type: ActionType
    data: Any
    timestamp: float = field(default_factory=time.time)

    def __str__(self) -> str:
        return f"Action({self.action_type.name}, data={self.data!r})"

    def __repr__(self) -> str:
        return (
            f"Action(action_type={self.action_type!r}, "
            f"data={self.data!r}, timestamp={self.timestamp})"
        )


# ---------------------------------------------------------------------------
# Doubly-linked list node
# ---------------------------------------------------------------------------

class Node:
    """A node in the doubly linked list that stores an :class:`Action`.

    Attributes:
        action: The action stored in this node.
        prev: Pointer to the previous node (or ``None``).
        next: Pointer to the next node (or ``None``).
    """

    __slots__ = ("action", "prev", "next")

    def __init__(self, action: Action) -> None:
        self.action: Action = action
        self.prev: Optional[Node] = None
        self.next: Optional[Node] = None

    def __repr__(self) -> str:
        return f"Node({self.action})"


# ---------------------------------------------------------------------------
# UndoRedoManager
# ---------------------------------------------------------------------------

class UndoRedoManager:
    """Manages an undo/redo history backed by a doubly linked list.

    The linked list grows as actions are executed.  A ``_current`` pointer
    always refers to the most-recently-applied action node (or ``None`` when
    the user has undone everything).

    The list layout looks like::

        sentinel_head <-> node_1 <-> node_2 <-> ... <-> node_n
                                                          ^
                                                       _current

    When the user undoes, ``_current`` moves left.  When the user redoes,
    ``_current`` moves right.  Executing a brand-new action while ``_current``
    is *not* at the tail removes every node after ``_current`` (truncating the
    redo branch) before appending the new node.

    Args:
        max_size: Optional upper bound on the number of stored actions.
            When the limit is reached the oldest action is evicted.
    """

    def __init__(self, max_size: Optional[int] = None) -> None:
        if max_size is not None and max_size < 1:
            raise ValueError("max_size must be at least 1")

        self._max_size: Optional[int] = max_size
        self._size: int = 0

        # Sentinel head simplifies edge-case handling (we never delete it).
        self._head: Node = Node(Action(ActionType.CUSTOM, "__sentinel__"))
        self._tail: Node = self._head  # last real node (or sentinel)
        self._current: Optional[Node] = None  # None ⇒ before first action

    # -- public API --------------------------------------------------------

    def execute(self, action: Action) -> None:
        """Execute *action* and append it to the history.

        If the user previously performed one or more undos (so ``_current`` is
        not at the tail), all nodes after ``_current`` are removed first.

        If *max_size* was set and appending the new node would exceed it, the
        oldest action is evicted.

        Args:
            action: The action to record.
        """
        new_node = Node(action)

        if self._current is None:
            # We are "before" the first action – truncate everything after
            # the sentinel head.
            self._truncate_after(self._head)
        else:
            # Truncate everything after _current.
            self._truncate_after(self._current)

        # Append after the insertion point (tail after truncation).
        self._tail.next = new_node
        new_node.prev = self._tail
        self._tail = new_node
        self._current = new_node
        self._size += 1

        # Enforce max_size by evicting the oldest action.
        if self._max_size is not None:
            while self._size > self._max_size:
                self._evict_oldest()

    def undo(self) -> Optional[Action]:
        """Undo the current action and return it.

        Returns:
            The action that was undone, or ``None`` if there is nothing to
            undo.
        """
        if not self.can_undo():
            return None

        assert self._current is not None
        undone = self._current.action
        # Move current back.  If prev is the sentinel, set current to None.
        if self._current.prev is self._head:
            self._current = None
        else:
            self._current = self._current.prev
        return undone

    def redo(self) -> Optional[Action]:
        """Redo the next action and return it.

        Returns:
            The action that was redone, or ``None`` if there is nothing to
            redo.
        """
        if not self.can_redo():
            return None

        if self._current is None:
            # We are before the first action; redo means go to the first real
            # node (i.e. sentinel.next).
            self._current = self._head.next
        else:
            self._current = self._current.next

        assert self._current is not None
        return self._current.action

    def can_undo(self) -> bool:
        """Return ``True`` if there is at least one action to undo."""
        return self._current is not None

    def can_redo(self) -> bool:
        """Return ``True`` if there is at least one action to redo."""
        if self._current is None:
            # Can redo if there is any real node after the sentinel.
            return self._head.next is not None
        return self._current.next is not None

    def get_history(self) -> List[Action]:
        """Return every action in chronological order.

        This traverses the entire linked list (excluding the sentinel) so it
        is O(n).
        """
        actions: List[Action] = []
        node = self._head.next
        while node is not None:
            actions.append(node.action)
            node = node.next
        return actions

    def get_current(self) -> Optional[Action]:
        """Return the action at the current pointer, or ``None``."""
        if self._current is None:
            return None
        return self._current.action

    def clear(self) -> None:
        """Remove all actions and reset the manager to its initial state."""
        self._truncate_after(self._head)
        self._current = None

    @property
    def size(self) -> int:
        """The number of actions currently stored in the history."""
        return self._size

    # -- dunder helpers ----------------------------------------------------

    def __str__(self) -> str:
        parts: list[str] = []
        node = self._head.next
        while node is not None:
            marker = " <-- current" if node is self._current else ""
            parts.append(f"  [{node.action}]{marker}")
            node = node.next
        body = "\n".join(parts) if parts else "  (empty)"
        return f"UndoRedoManager(size={self._size}):\n{body}"

    def __repr__(self) -> str:
        return (
            f"UndoRedoManager(size={self._size}, "
            f"max_size={self._max_size}, "
            f"current={self._current!r})"
        )

    # -- private helpers ---------------------------------------------------

    def _truncate_after(self, node: Node) -> None:
        """Remove every node that follows *node*.

        This is used when executing a new action to discard the redo branch,
        and also by :meth:`clear`.
        """
        removed = node.next
        while removed is not None:
            nxt = removed.next
            removed.prev = None
            removed.next = None
            self._size -= 1
            removed = nxt
        node.next = None
        self._tail = node

    def _evict_oldest(self) -> None:
        """Remove the oldest (first real) node to honour *max_size*."""
        oldest = self._head.next
        if oldest is None:
            return  # nothing to evict

        # If _current points to the node being evicted, move _current.
        if self._current is oldest:
            self._current = None

        self._head.next = oldest.next
        if oldest.next is not None:
            oldest.next.prev = self._head
        else:
            # The list is now empty (only sentinel remains).
            self._tail = self._head

        oldest.prev = None
        oldest.next = None
        self._size -= 1
