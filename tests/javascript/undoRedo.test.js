/**
 * @fileoverview Jest tests for the UndoRedoManager (JavaScript).
 *
 * Run:  npx jest
 */

"use strict";

const { ActionType, Action, Node, UndoRedoManager } = require("../../src/javascript/undoRedo");

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

function makeAction(type = ActionType.INSERT, data = null, ts = 0) {
  return new Action(type, data, ts);
}

// ---------------------------------------------------------------------------
// Execute
// ---------------------------------------------------------------------------

describe("execute", () => {
  test("single action", () => {
    const mgr = new UndoRedoManager();
    const action = makeAction(ActionType.INSERT, "a");
    mgr.execute(action);

    expect(mgr.size).toBe(1);
    expect(mgr.getCurrent()).toBe(action);
  });

  test("multiple actions", () => {
    const mgr = new UndoRedoManager();
    const actions = [0, 1, 2, 3, 4].map((i) => makeAction(ActionType.INSERT, i));
    actions.forEach((a) => mgr.execute(a));

    expect(mgr.size).toBe(5);
    expect(mgr.getCurrent()).toBe(actions[4]);
    expect(mgr.getHistory()).toEqual(actions);
  });
});

// ---------------------------------------------------------------------------
// Undo
// ---------------------------------------------------------------------------

describe("undo", () => {
  test("single undo", () => {
    const mgr = new UndoRedoManager();
    const action = makeAction(ActionType.INSERT, "a");
    mgr.execute(action);

    expect(mgr.undo()).toBe(action);
    expect(mgr.getCurrent()).toBeNull();
    expect(mgr.canUndo()).toBe(false);
  });

  test("multiple undos", () => {
    const mgr = new UndoRedoManager();
    const a1 = makeAction(ActionType.INSERT, "a1");
    const a2 = makeAction(ActionType.INSERT, "a2");
    const a3 = makeAction(ActionType.INSERT, "a3");
    mgr.execute(a1);
    mgr.execute(a2);
    mgr.execute(a3);

    expect(mgr.undo()).toBe(a3);
    expect(mgr.getCurrent()).toBe(a2);
    expect(mgr.undo()).toBe(a2);
    expect(mgr.getCurrent()).toBe(a1);
    expect(mgr.undo()).toBe(a1);
    expect(mgr.getCurrent()).toBeNull();
  });

  test("undo when empty", () => {
    const mgr = new UndoRedoManager();
    expect(mgr.undo()).toBeNull();
  });

  test("undo when already fully undone", () => {
    const mgr = new UndoRedoManager();
    mgr.execute(makeAction(ActionType.INSERT, "x"));
    mgr.undo();
    expect(mgr.undo()).toBeNull();
  });
});

// ---------------------------------------------------------------------------
// Redo
// ---------------------------------------------------------------------------

describe("redo", () => {
  test("single redo", () => {
    const mgr = new UndoRedoManager();
    const action = makeAction(ActionType.INSERT, "a");
    mgr.execute(action);
    mgr.undo();

    expect(mgr.redo()).toBe(action);
    expect(mgr.getCurrent()).toBe(action);
  });

  test("multiple redos", () => {
    const mgr = new UndoRedoManager();
    const a1 = makeAction(ActionType.INSERT, "a1");
    const a2 = makeAction(ActionType.INSERT, "a2");
    const a3 = makeAction(ActionType.INSERT, "a3");
    mgr.execute(a1);
    mgr.execute(a2);
    mgr.execute(a3);
    mgr.undo();
    mgr.undo();
    mgr.undo();

    expect(mgr.redo()).toBe(a1);
    expect(mgr.redo()).toBe(a2);
    expect(mgr.redo()).toBe(a3);
  });

  test("redo when at end", () => {
    const mgr = new UndoRedoManager();
    mgr.execute(makeAction(ActionType.INSERT, "a"));
    expect(mgr.redo()).toBeNull();
  });

  test("redo on empty manager", () => {
    const mgr = new UndoRedoManager();
    expect(mgr.redo()).toBeNull();
  });
});

// ---------------------------------------------------------------------------
// Truncation
// ---------------------------------------------------------------------------

describe("truncation", () => {
  test("undo then execute truncates redo branch", () => {
    const mgr = new UndoRedoManager();
    const a1 = makeAction(ActionType.INSERT, "a1");
    const a2 = makeAction(ActionType.INSERT, "a2");
    const a3 = makeAction(ActionType.INSERT, "a3");
    mgr.execute(a1);
    mgr.execute(a2);
    mgr.execute(a3);

    mgr.undo(); // current → a2
    mgr.undo(); // current → a1

    const newAction = makeAction(ActionType.INSERT, "new");
    mgr.execute(newAction);

    expect(mgr.size).toBe(2);
    expect(mgr.getHistory()).toEqual([a1, newAction]);
    expect(mgr.canRedo()).toBe(false);
  });

  test("undo all then execute replaces everything", () => {
    const mgr = new UndoRedoManager();
    mgr.execute(makeAction(ActionType.INSERT, "a1"));
    mgr.execute(makeAction(ActionType.INSERT, "a2"));
    mgr.undo();
    mgr.undo();

    const fresh = makeAction(ActionType.INSERT, "fresh");
    mgr.execute(fresh);

    expect(mgr.size).toBe(1);
    expect(mgr.getHistory()).toEqual([fresh]);
  });
});

// ---------------------------------------------------------------------------
// canUndo / canRedo
// ---------------------------------------------------------------------------

describe("canUndo / canRedo", () => {
  test("boolean checks", () => {
    const mgr = new UndoRedoManager();

    expect(mgr.canUndo()).toBe(false);
    expect(mgr.canRedo()).toBe(false);

    mgr.execute(makeAction(ActionType.INSERT, "x"));
    expect(mgr.canUndo()).toBe(true);
    expect(mgr.canRedo()).toBe(false);

    mgr.undo();
    expect(mgr.canUndo()).toBe(false);
    expect(mgr.canRedo()).toBe(true);

    mgr.redo();
    expect(mgr.canUndo()).toBe(true);
    expect(mgr.canRedo()).toBe(false);
  });
});

// ---------------------------------------------------------------------------
// getHistory
// ---------------------------------------------------------------------------

describe("getHistory", () => {
  test("returns all actions in order", () => {
    const mgr = new UndoRedoManager();
    const actions = [0, 1, 2, 3].map((i) => makeAction(ActionType.INSERT, i));
    actions.forEach((a) => mgr.execute(a));

    expect(mgr.getHistory()).toEqual(actions);
  });

  test("after undo actions remain in list", () => {
    const mgr = new UndoRedoManager();
    const a1 = makeAction(ActionType.INSERT, "a1");
    const a2 = makeAction(ActionType.INSERT, "a2");
    mgr.execute(a1);
    mgr.execute(a2);
    mgr.undo();

    expect(mgr.getHistory()).toEqual([a1, a2]);
  });

  test("empty history", () => {
    const mgr = new UndoRedoManager();
    expect(mgr.getHistory()).toEqual([]);
  });
});

// ---------------------------------------------------------------------------
// clear
// ---------------------------------------------------------------------------

describe("clear", () => {
  test("resets the manager", () => {
    const mgr = new UndoRedoManager();
    for (let i = 0; i < 5; i++) {
      mgr.execute(makeAction(ActionType.INSERT, i));
    }
    mgr.clear();

    expect(mgr.size).toBe(0);
    expect(mgr.getHistory()).toEqual([]);
    expect(mgr.getCurrent()).toBeNull();
    expect(mgr.canUndo()).toBe(false);
    expect(mgr.canRedo()).toBe(false);
  });
});

// ---------------------------------------------------------------------------
// maxSize
// ---------------------------------------------------------------------------

describe("maxSize", () => {
  test("evicts oldest when exceeded", () => {
    const mgr = new UndoRedoManager(3);
    const actions = [0, 1, 2, 3, 4].map((i) => makeAction(ActionType.INSERT, i));
    actions.forEach((a) => mgr.execute(a));

    expect(mgr.size).toBe(3);
    expect(mgr.getHistory()).toEqual(actions.slice(2));
  });

  test("maxSize of 1", () => {
    const mgr = new UndoRedoManager(1);
    const a1 = makeAction(ActionType.INSERT, "a");
    const a2 = makeAction(ActionType.INSERT, "b");
    mgr.execute(a1);
    mgr.execute(a2);

    expect(mgr.size).toBe(1);
    expect(mgr.getHistory()).toEqual([a2]);
  });

  test("invalid maxSize throws", () => {
    expect(() => new UndoRedoManager(0)).toThrow();
    expect(() => new UndoRedoManager(-5)).toThrow();
  });
});

// ---------------------------------------------------------------------------
// Complex sequence
// ---------------------------------------------------------------------------

describe("complex sequence", () => {
  test("mix of operations", () => {
    const mgr = new UndoRedoManager();

    const a1 = makeAction(ActionType.INSERT, "ins1");
    const a2 = makeAction(ActionType.INSERT, "ins2");
    const a3 = makeAction(ActionType.DELETE, "del1");
    const a4 = makeAction(ActionType.REPLACE, "rep1");
    const a5 = makeAction(ActionType.INSERT, "ins3");

    mgr.execute(a1);
    mgr.execute(a2);
    mgr.execute(a3);
    mgr.execute(a4);

    expect(mgr.size).toBe(4);
    expect(mgr.getCurrent()).toBe(a4);

    mgr.undo();
    mgr.undo();
    expect(mgr.getCurrent()).toBe(a2);

    mgr.execute(a5);
    expect(mgr.size).toBe(3);
    expect(mgr.getHistory()).toEqual([a1, a2, a5]);

    mgr.undo();
    mgr.undo();
    mgr.undo();
    expect(mgr.getCurrent()).toBeNull();
    expect(mgr.canUndo()).toBe(false);
    expect(mgr.canRedo()).toBe(true);

    mgr.redo();
    mgr.redo();
    mgr.redo();
    expect(mgr.getCurrent()).toBe(a5);
    expect(mgr.canRedo()).toBe(false);
  });

  test("alternating undo/redo", () => {
    const mgr = new UndoRedoManager();
    const a1 = makeAction(ActionType.INSERT, "a1");
    const a2 = makeAction(ActionType.INSERT, "a2");
    mgr.execute(a1);
    mgr.execute(a2);

    expect(mgr.undo()).toBe(a2);
    expect(mgr.redo()).toBe(a2);
    expect(mgr.undo()).toBe(a2);
    expect(mgr.undo()).toBe(a1);
    expect(mgr.redo()).toBe(a1);
    expect(mgr.redo()).toBe(a2);
  });
});

// ---------------------------------------------------------------------------
// String representations
// ---------------------------------------------------------------------------

describe("toString", () => {
  test("Node toString", () => {
    const n = new Node(makeAction(ActionType.INSERT, "test"));
    expect(n.toString()).toContain("INSERT");
  });

  test("Action toString", () => {
    const a = makeAction(ActionType.INSERT, { key: "val" });
    expect(a.toString()).toContain("INSERT");
    expect(a.toString()).toContain("key");
  });

  test("Manager toString with actions", () => {
    const mgr = new UndoRedoManager();
    mgr.execute(makeAction(ActionType.INSERT, "hello"));
    const s = mgr.toString();
    expect(s).toContain("current");
    expect(s).toContain("hello");
  });

  test("Manager toString empty", () => {
    const mgr = new UndoRedoManager();
    expect(mgr.toString()).toContain("(empty)");
  });
});
