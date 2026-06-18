"""
Text Editor Example — demonstrates the UndoRedoManager in a realistic scenario.

Run directly::

    python -m src.python.text_editor_example

Or::

    python src/python/text_editor_example.py
"""

from __future__ import annotations

import sys
import os

# Allow running as a standalone script from the project root.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from src.python.undo_redo import Action, ActionType, UndoRedoManager


class TextEditor:
    """A tiny text editor that records every mutation for undo/redo.

    Internally the buffer is just a Python ``list[str]`` (one string per
    character), but any realistic backing store would work.  The important
    part is that every mutation goes through the :class:`UndoRedoManager`.

    Attributes:
        buffer: The current text content as a string.
        manager: The underlying undo/redo history manager.
    """

    def __init__(self, max_history: int | None = None) -> None:
        self._buffer: list[str] = []
        self.manager = UndoRedoManager(max_size=max_history)

    # -- public API --------------------------------------------------------

    @property
    def text(self) -> str:
        """Return the current text content."""
        return "".join(self._buffer)

    def insert_text(self, position: int, text: str) -> None:
        """Insert *text* at *position*.

        Args:
            position: Zero-based index where the text will be inserted.
            text: The string to insert.
        """
        action = Action(
            action_type=ActionType.INSERT,
            data={"position": position, "text": text},
        )
        self._apply(action)
        self.manager.execute(action)

    def delete_text(self, position: int, length: int) -> None:
        """Delete *length* characters starting at *position*.

        Args:
            position: Zero-based start index.
            length: Number of characters to remove.
        """
        deleted = "".join(self._buffer[position : position + length])
        action = Action(
            action_type=ActionType.DELETE,
            data={"position": position, "length": length, "deleted": deleted},
        )
        self._apply(action)
        self.manager.execute(action)

    def replace_text(self, position: int, length: int, new_text: str) -> None:
        """Replace *length* characters at *position* with *new_text*.

        Args:
            position: Zero-based start index.
            length: Number of characters to replace.
            new_text: The replacement string.
        """
        old_text = "".join(self._buffer[position : position + length])
        action = Action(
            action_type=ActionType.REPLACE,
            data={
                "position": position,
                "length": length,
                "old_text": old_text,
                "new_text": new_text,
            },
        )
        self._apply(action)
        self.manager.execute(action)

    def undo(self) -> str | None:
        """Undo the last action.  Returns a description of what was undone."""
        action = self.manager.undo()
        if action is None:
            return None
        self._reverse(action)
        return str(action)

    def redo(self) -> str | None:
        """Redo the next action.  Returns a description of what was redone."""
        action = self.manager.redo()
        if action is None:
            return None
        self._apply(action)
        return str(action)

    # -- display helpers ---------------------------------------------------

    def print_state(self, label: str = "") -> None:
        """Print the editor buffer and the linked-list structure."""
        if label:
            print(f"\n{'=' * 60}")
            print(f"  {label}")
            print(f"{'=' * 60}")
        print(f'  Buffer : "{self.text}"')
        print(f"  History: {self.manager.size} action(s)")
        print(self.manager)

    # -- private helpers ---------------------------------------------------

    def _apply(self, action: Action) -> None:
        """Apply *action* forward to the buffer."""
        d = action.data
        if action.action_type is ActionType.INSERT:
            for i, ch in enumerate(d["text"]):
                self._buffer.insert(d["position"] + i, ch)
        elif action.action_type is ActionType.DELETE:
            del self._buffer[d["position"] : d["position"] + d["length"]]
        elif action.action_type is ActionType.REPLACE:
            del self._buffer[d["position"] : d["position"] + d["length"]]
            for i, ch in enumerate(d["new_text"]):
                self._buffer.insert(d["position"] + i, ch)

    def _reverse(self, action: Action) -> None:
        """Apply the *inverse* of *action* to the buffer."""
        d = action.data
        if action.action_type is ActionType.INSERT:
            del self._buffer[d["position"] : d["position"] + len(d["text"])]
        elif action.action_type is ActionType.DELETE:
            for i, ch in enumerate(d["deleted"]):
                self._buffer.insert(d["position"] + i, ch)
        elif action.action_type is ActionType.REPLACE:
            del self._buffer[d["position"] : d["position"] + len(d["new_text"])]
            for i, ch in enumerate(d["old_text"]):
                self._buffer.insert(d["position"] + i, ch)


# ---------------------------------------------------------------------------
# Interactive demo
# ---------------------------------------------------------------------------

def main() -> None:
    """Run a step-by-step demo of the text editor."""
    print("╔══════════════════════════════════════════════════════════╗")
    print("║     Linked-List Undo/Redo — Text Editor Demo           ║")
    print("╚══════════════════════════════════════════════════════════╝")

    editor = TextEditor()

    # Step 1 — insert "Hello"
    editor.insert_text(0, "Hello")
    editor.print_state("Step 1: Insert 'Hello'")

    # Step 2 — insert " World"
    editor.insert_text(5, " World")
    editor.print_state("Step 2: Insert ' World'")

    # Step 3 — insert "!"
    editor.insert_text(11, "!")
    editor.print_state("Step 3: Insert '!'")

    # Step 4 — undo (remove "!")
    editor.undo()
    editor.print_state("Step 4: Undo (remove '!')")

    # Step 5 — undo (remove " World")
    editor.undo()
    editor.print_state("Step 5: Undo (remove ' World')")

    # Step 6 — redo (re-insert " World")
    editor.redo()
    editor.print_state("Step 6: Redo (re-insert ' World')")

    # Step 7 — insert " Python" (truncates the old redo branch)
    editor.insert_text(11, " Python")
    editor.print_state("Step 7: Insert ' Python' (redo branch truncated)")

    # Step 8 — replace "World" with "Universe"
    editor.replace_text(6, 5, "Universe")
    editor.print_state("Step 8: Replace 'World' → 'Universe'")

    # Step 9 — delete " Python"
    editor.delete_text(14, 7)
    editor.print_state("Step 9: Delete ' Python'")

    # Step 10 — undo three times back to "Hello World"
    editor.undo()
    editor.undo()
    editor.undo()
    editor.print_state("Step 10: Undo ×3 → back to 'Hello World'")

    # Step 11 — redo all the way forward
    editor.redo()
    editor.redo()
    editor.redo()
    editor.print_state("Step 11: Redo ×3 → forward to latest")

    # Summary
    print("\n" + "=" * 60)
    print("  Full history dump:")
    for i, action in enumerate(editor.manager.get_history(), 1):
        print(f"    {i}. {action}")
    print("=" * 60)
    print("  Demo complete.")


if __name__ == "__main__":
    main()
