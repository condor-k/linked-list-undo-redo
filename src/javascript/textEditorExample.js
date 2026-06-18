/**
 * @fileoverview Text Editor Example — demonstrates UndoRedoManager in Node.js.
 *
 * Run:  node src/javascript/textEditorExample.js
 */

"use strict";

const { ActionType, Action, UndoRedoManager } = require("./undoRedo");

// ---------------------------------------------------------------------------
// TextEditor class
// ---------------------------------------------------------------------------

class TextEditor {
  /**
   * @param {number|null} [maxHistory=null] - Optional history size limit.
   */
  constructor(maxHistory = null) {
    /** @private @type {string[]} */
    this._buffer = [];
    /** @type {UndoRedoManager} */
    this.manager = new UndoRedoManager(maxHistory);
  }

  /** @returns {string} Current text content. */
  get text() {
    return this._buffer.join("");
  }

  /**
   * Insert text at a given position.
   * @param {number} position - Zero-based index.
   * @param {string} text - String to insert.
   */
  insertText(position, text) {
    const action = new Action(ActionType.INSERT, { position, text });
    this._apply(action);
    this.manager.execute(action);
  }

  /**
   * Delete characters.
   * @param {number} position - Start index.
   * @param {number} length - Number of characters.
   */
  deleteText(position, length) {
    const deleted = this._buffer.slice(position, position + length).join("");
    const action = new Action(ActionType.DELETE, { position, length, deleted });
    this._apply(action);
    this.manager.execute(action);
  }

  /**
   * Replace characters with new text.
   * @param {number} position - Start index.
   * @param {number} length - Characters to replace.
   * @param {string} newText - Replacement string.
   */
  replaceText(position, length, newText) {
    const oldText = this._buffer.slice(position, position + length).join("");
    const action = new Action(ActionType.REPLACE, {
      position,
      length,
      oldText,
      newText,
    });
    this._apply(action);
    this.manager.execute(action);
  }

  /** @returns {string|null} Description of undone action. */
  undo() {
    const action = this.manager.undo();
    if (!action) return null;
    this._reverse(action);
    return action.toString();
  }

  /** @returns {string|null} Description of redone action. */
  redo() {
    const action = this.manager.redo();
    if (!action) return null;
    this._apply(action);
    return action.toString();
  }

  /**
   * Print current state.
   * @param {string} [label=""]
   */
  printState(label = "") {
    if (label) {
      console.log(`\n${"=".repeat(60)}`);
      console.log(`  ${label}`);
      console.log("=".repeat(60));
    }
    console.log(`  Buffer : "${this.text}"`);
    console.log(`  History: ${this.manager.size} action(s)`);
    console.log(this.manager.toString());
  }

  // -- private helpers ----------------------------------------------------

  /** @private */
  _apply(action) {
    const d = action.data;
    if (action.actionType === ActionType.INSERT) {
      const chars = d.text.split("");
      this._buffer.splice(d.position, 0, ...chars);
    } else if (action.actionType === ActionType.DELETE) {
      this._buffer.splice(d.position, d.length);
    } else if (action.actionType === ActionType.REPLACE) {
      this._buffer.splice(d.position, d.length, ...d.newText.split(""));
    }
  }

  /** @private */
  _reverse(action) {
    const d = action.data;
    if (action.actionType === ActionType.INSERT) {
      this._buffer.splice(d.position, d.text.length);
    } else if (action.actionType === ActionType.DELETE) {
      this._buffer.splice(d.position, 0, ...d.deleted.split(""));
    } else if (action.actionType === ActionType.REPLACE) {
      this._buffer.splice(d.position, d.newText.length, ...d.oldText.split(""));
    }
  }
}

// ---------------------------------------------------------------------------
// Demo
// ---------------------------------------------------------------------------

function main() {
  console.log("╔══════════════════════════════════════════════════════════╗");
  console.log("║     Linked-List Undo/Redo — Text Editor Demo (JS)      ║");
  console.log("╚══════════════════════════════════════════════════════════╝");

  const editor = new TextEditor();

  editor.insertText(0, "Hello");
  editor.printState("Step 1: Insert 'Hello'");

  editor.insertText(5, " World");
  editor.printState("Step 2: Insert ' World'");

  editor.insertText(11, "!");
  editor.printState("Step 3: Insert '!'");

  editor.undo();
  editor.printState("Step 4: Undo (remove '!')");

  editor.undo();
  editor.printState("Step 5: Undo (remove ' World')");

  editor.redo();
  editor.printState("Step 6: Redo (re-insert ' World')");

  editor.insertText(11, " JavaScript");
  editor.printState("Step 7: Insert ' JavaScript' (redo branch truncated)");

  editor.replaceText(6, 5, "Universe");
  editor.printState("Step 8: Replace 'World' → 'Universe'");

  editor.deleteText(14, 11);
  editor.printState("Step 9: Delete ' JavaScript'");

  editor.undo();
  editor.undo();
  editor.undo();
  editor.printState("Step 10: Undo ×3 → back to 'Hello World'");

  editor.redo();
  editor.redo();
  editor.redo();
  editor.printState("Step 11: Redo ×3 → forward to latest");

  console.log(`\n${"=".repeat(60)}`);
  console.log("  Full history dump:");
  editor.manager.getHistory().forEach((action, i) => {
    console.log(`    ${i + 1}. ${action}`);
  });
  console.log("=".repeat(60));
  console.log("  Demo complete.");
}

main();
