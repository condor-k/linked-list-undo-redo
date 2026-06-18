/**
 * @fileoverview Undo/Redo Manager using a Doubly Linked List — JavaScript (ES6).
 *
 * Provides Action, Node, and UndoRedoManager classes that mirror the Python
 * implementation.  Every executed action becomes a node in the linked list;
 * a "current" pointer tracks the user's position for O(1) undo/redo.
 *
 * @module undoRedo
 */

"use strict";

// ---------------------------------------------------------------------------
// ActionType enum (plain object)
// ---------------------------------------------------------------------------

/**
 * Supported action types.
 * @enum {string}
 */
const ActionType = Object.freeze({
  INSERT: "INSERT",
  DELETE: "DELETE",
  REPLACE: "REPLACE",
  FORMAT: "FORMAT",
  CUSTOM: "CUSTOM",
});

// ---------------------------------------------------------------------------
// Action class
// ---------------------------------------------------------------------------

/**
 * Represents a single undoable/redoable command.
 */
class Action {
  /**
   * @param {string} actionType - One of the ActionType values.
   * @param {*} data - Arbitrary payload describing the change.
   * @param {number} [timestamp=Date.now()] - Unix-epoch milliseconds.
   */
  constructor(actionType, data, timestamp = Date.now()) {
    /** @type {string} */
    this.actionType = actionType;
    /** @type {*} */
    this.data = data;
    /** @type {number} */
    this.timestamp = timestamp;
  }

  /**
   * Human-readable description.
   * @returns {string}
   */
  toString() {
    return `Action(${this.actionType}, data=${JSON.stringify(this.data)})`;
  }
}

// ---------------------------------------------------------------------------
// Node class
// ---------------------------------------------------------------------------

/**
 * A node in the doubly linked list.
 */
class Node {
  /**
   * @param {Action} action - The action stored in this node.
   */
  constructor(action) {
    /** @type {Action} */
    this.action = action;
    /** @type {Node|null} */
    this.prev = null;
    /** @type {Node|null} */
    this.next = null;
  }

  toString() {
    return `Node(${this.action})`;
  }
}

// ---------------------------------------------------------------------------
// UndoRedoManager class
// ---------------------------------------------------------------------------

/**
 * Manages undo/redo history with a doubly linked list.
 *
 * Layout:
 *   sentinelHead <-> node1 <-> node2 <-> ... <-> nodeN
 *                                                  ^
 *                                               _current
 */
class UndoRedoManager {
  /**
   * @param {number|null} [maxSize=null] - Optional cap on history length.
   */
  constructor(maxSize = null) {
    if (maxSize !== null && maxSize < 1) {
      throw new RangeError("maxSize must be at least 1");
    }

    /** @private */
    this._maxSize = maxSize;
    /** @private */
    this._size = 0;

    // Sentinel head (never deleted).
    /** @private */
    this._head = new Node(new Action(ActionType.CUSTOM, "__sentinel__"));
    /** @private */
    this._tail = this._head;
    /** @private */
    this._current = null;
  }

  // -- public API ---------------------------------------------------------

  /**
   * The number of actions currently stored.
   * @type {number}
   */
  get size() {
    return this._size;
  }

  /**
   * Execute an action and append it to history.
   *
   * If the user previously undid actions, nodes after `_current` are
   * truncated before appending.
   *
   * @param {Action} action - The action to record.
   */
  execute(action) {
    const newNode = new Node(action);

    if (this._current === null) {
      this._truncateAfter(this._head);
    } else {
      this._truncateAfter(this._current);
    }

    this._tail.next = newNode;
    newNode.prev = this._tail;
    this._tail = newNode;
    this._current = newNode;
    this._size += 1;

    if (this._maxSize !== null) {
      while (this._size > this._maxSize) {
        this._evictOldest();
      }
    }
  }

  /**
   * Undo the current action.
   * @returns {Action|null} The undone action, or null.
   */
  undo() {
    if (!this.canUndo()) return null;

    const undone = this._current.action;
    if (this._current.prev === this._head) {
      this._current = null;
    } else {
      this._current = this._current.prev;
    }
    return undone;
  }

  /**
   * Redo the next action.
   * @returns {Action|null} The redone action, or null.
   */
  redo() {
    if (!this.canRedo()) return null;

    if (this._current === null) {
      this._current = this._head.next;
    } else {
      this._current = this._current.next;
    }
    return this._current.action;
  }

  /**
   * @returns {boolean} True if there is an action to undo.
   */
  canUndo() {
    return this._current !== null;
  }

  /**
   * @returns {boolean} True if there is an action to redo.
   */
  canRedo() {
    if (this._current === null) {
      return this._head.next !== null;
    }
    return this._current.next !== null;
  }

  /**
   * Return all actions in chronological order.
   * @returns {Action[]}
   */
  getHistory() {
    const actions = [];
    let node = this._head.next;
    while (node !== null) {
      actions.push(node.action);
      node = node.next;
    }
    return actions;
  }

  /**
   * Return the action at the current pointer.
   * @returns {Action|null}
   */
  getCurrent() {
    return this._current ? this._current.action : null;
  }

  /**
   * Remove all actions and reset the manager.
   */
  clear() {
    this._truncateAfter(this._head);
    this._current = null;
  }

  /**
   * Human-readable dump of the linked list.
   * @returns {string}
   */
  toString() {
    const parts = [];
    let node = this._head.next;
    while (node !== null) {
      const marker = node === this._current ? " <-- current" : "";
      parts.push(`  [${node.action}]${marker}`);
      node = node.next;
    }
    const body = parts.length > 0 ? parts.join("\n") : "  (empty)";
    return `UndoRedoManager(size=${this._size}):\n${body}`;
  }

  // -- private helpers ----------------------------------------------------

  /**
   * Remove every node after `node`.
   * @private
   * @param {Node} node
   */
  _truncateAfter(node) {
    let removed = node.next;
    while (removed !== null) {
      const nxt = removed.next;
      removed.prev = null;
      removed.next = null;
      this._size -= 1;
      removed = nxt;
    }
    node.next = null;
    this._tail = node;
  }

  /**
   * Remove the oldest (first real) node.
   * @private
   */
  _evictOldest() {
    const oldest = this._head.next;
    if (oldest === null) return;

    if (this._current === oldest) {
      this._current = null;
    }

    this._head.next = oldest.next;
    if (oldest.next !== null) {
      oldest.next.prev = this._head;
    } else {
      this._tail = this._head;
    }
    oldest.prev = null;
    oldest.next = null;
    this._size -= 1;
  }
}

// ---------------------------------------------------------------------------
// Exports
// ---------------------------------------------------------------------------

module.exports = { ActionType, Action, Node, UndoRedoManager };
