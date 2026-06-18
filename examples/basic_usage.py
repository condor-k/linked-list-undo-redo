"""
Basic Usage Example — Undo/Redo Manager.

A beginner-friendly walkthrough of the core API.
Run:  python examples/basic_usage.py
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.python.undo_redo import Action, ActionType, UndoRedoManager


def main() -> None:
    print("=== Basic Undo/Redo Usage ===\n")

    # 1. Create a manager.
    manager = UndoRedoManager()
    print("Created an empty UndoRedoManager.")
    print(f"  can_undo={manager.can_undo()}, can_redo={manager.can_redo()}\n")

    # 2. Execute some actions.
    actions_data = [
        ("Type 'H'",   ActionType.INSERT),
        ("Type 'e'",   ActionType.INSERT),
        ("Type 'l'",   ActionType.INSERT),
        ("Type 'l'",   ActionType.INSERT),
        ("Type 'o'",   ActionType.INSERT),
    ]

    for desc, atype in actions_data:
        action = Action(action_type=atype, data=desc)
        manager.execute(action)
        print(f"Executed: {action}")

    print(f"\nHistory size: {manager.size}")
    print(f"Current action: {manager.get_current()}\n")

    # 3. Undo a couple of times.
    print("--- Undoing 2 actions ---")
    for _ in range(2):
        undone = manager.undo()
        print(f"  Undone: {undone}")

    print(f"Current action: {manager.get_current()}")
    print(f"can_undo={manager.can_undo()}, can_redo={manager.can_redo()}\n")

    # 4. Redo one action.
    print("--- Redoing 1 action ---")
    redone = manager.redo()
    print(f"  Redone: {redone}")
    print(f"Current action: {manager.get_current()}\n")

    # 5. Execute a new action (this truncates the redo branch).
    print("--- Executing new action (truncates redo branch) ---")
    new_action = Action(action_type=ActionType.REPLACE, data="Replace 'l' with 'L'")
    manager.execute(new_action)
    print(f"  Executed: {new_action}")
    print(f"  History size: {manager.size}")
    print(f"  can_redo={manager.can_redo()}")
    print()

    # 6. Print the full history.
    print("--- Full history ---")
    for i, action in enumerate(manager.get_history(), 1):
        print(f"  {i}. {action}")

    # 7. Clear everything.
    print("\n--- Clearing history ---")
    manager.clear()
    print(f"  History size: {manager.size}")
    print(f"  can_undo={manager.can_undo()}, can_redo={manager.can_redo()}")

    print("\nDone!")


if __name__ == "__main__":
    main()
