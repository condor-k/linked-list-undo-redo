<![CDATA[# 🔗 Linked List Undo/Redo: A Complete Guide & Implementation

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![JavaScript ES6+](https://img.shields.io/badge/JavaScript-ES6%2B-f7df1e.svg)](https://developer.mozilla.org/en-US/docs/Web/JavaScript)
[![C11](https://img.shields.io/badge/C-C11-00599C.svg)](https://en.cppreference.com/w/c/11)

> A production-quality guide and multi-language implementation of the **Undo/Redo** pattern
> powered by **Doubly Linked Lists** — the same data structure behind your favourite text
> editors, design tools, and IDEs.

---

## 📑 Table of Contents

- [Introduction](#-introduction)
  - [What is Undo/Redo?](#what-is-undoredo)
  - [Why Linked Lists?](#why-linked-lists-for-undoredo)
  - [Real-World Applications](#real-world-applications)
- [Core Concepts](#-core-concepts)
  - [The Command Pattern](#the-command-pattern)
  - [Doubly Linked List as Backbone](#doubly-linked-list-as-backbone)
  - [State vs Command Approach](#state-management-vs-command-based-approach)
- [How It Works — Step by Step](#-how-it-works--step-by-step)
- [Complexity Analysis](#-complexity-analysis)
- [Implementations](#-implementations)
- [Alternative Approaches](#-alternative-approaches)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [Contributing & License](#-contributing--license)

---

## 🧭 Introduction

### What is Undo/Redo?

**Undo** reverses the most recent action a user performed; **Redo** re-applies an action
that was previously undone. Together they form one of the most fundamental interaction
patterns in modern software:

| Shortcut | Action | Meaning |
|----------|--------|---------|
| `Ctrl+Z` / `⌘Z` | Undo | Step backward in history |
| `Ctrl+Y` / `⌘⇧Z` | Redo | Step forward in history |

Behind the scenes, the application must maintain an **ordered history** of actions and a
**cursor** that tracks the user's current position within that history.

### Why Linked Lists for Undo/Redo?

A **Doubly Linked List** (DLL) is a natural fit because:

| Requirement | DLL Advantage |
|-------------|---------------|
| Traverse history in both directions | `prev` / `next` pointers give O(1) bidirectional movement |
| Insert new actions at the cursor | O(1) insertion — no shifting required |
| Truncate the redo branch after a new action | Simply repoint the `next` pointer; orphaned nodes are freed |
| No fixed capacity | Grows dynamically, unlike a fixed-size array |

### Real-World Applications

| Application | How Undo/Redo Is Used |
|---|---|
| **Text Editors** (VS Code, Vim, Sublime) | Every keystroke or edit block is a reversible command |
| **Image Editors** (Photoshop, GIMP) | Brush strokes, filters, transforms are stored as actions |
| **IDEs** (IntelliJ, Eclipse) | Refactoring operations, code edits |
| **Web Browsers** | Back / Forward navigation through page history |
| **Spreadsheets** (Excel, Google Sheets) | Cell edits, formula changes |
| **CAD Software** (AutoCAD, Fusion 360) | Geometry modifications, constraint edits |

---

## 🧩 Core Concepts

### The Command Pattern

The **Command Pattern** encapsulates an action as an object, giving it a uniform
interface with (at minimum) two methods:

- **`execute()`** — perform the action
- **`undo()`** — reverse the action

This decouples the *invoker* (UI, keyboard shortcut) from the *receiver* (document,
canvas) and makes every action a first-class, storable entity.

```text
┌──────────┐       ┌──────────────┐       ┌──────────┐
│  Invoker │──────▶│   Command    │──────▶│ Receiver │
│ (User)   │       │ execute()    │       │ (Doc)    │
└──────────┘       │ undo()       │       └──────────┘
                   └──────────────┘
```

### Doubly Linked List as Backbone

Each node in the list stores one **Command** object. A special pointer — `current` —
marks the last executed action:

```mermaid
graph LR
    HEAD["HEAD (sentinel)"]
    A["Action A"]
    B["Action B"]
    C["Action C ← current"]

    HEAD <--> A <--> B <--> C

    style C fill:#4CAF50,color:#fff,stroke:#388E3C,stroke-width:2px
    style HEAD fill:#9E9E9E,color:#fff,stroke:#757575
```

- **Undo** moves `current` one node to the left.
- **Redo** moves `current` one node to the right.
- **New action** inserts after `current` and discards everything to the right.

### State Management vs Command-Based Approach

| Aspect | State Snapshots | Command-Based (this project) |
|--------|-----------------|------------------------------|
| **Storage** | Full copy of state per step | Only the delta (command) per step |
| **Memory** | High — O(n × S) where S = state size | Low — O(n × C) where C = command size |
| **Undo speed** | O(1) — just swap the state | O(1) — call `command.undo()` |
| **Complexity** | Simple to implement | Requires each action to be reversible |
| **Best for** | Small states, prototyping | Large states, production systems |

---

## 🚶 How It Works — Step by Step

The following diagrams walk through a complete lifecycle using a text-editor example where
the user types the characters **A**, **B**, **C**.

### Step 1 — Initial State (Empty History)

The list contains only the sentinel HEAD node. `current` points to HEAD, meaning no
actions have been performed.

```mermaid
graph LR
    HEAD["HEAD ← current"]

    style HEAD fill:#9E9E9E,color:#fff,stroke:#757575
```

### Step 2 — User Types "A" (Execute Action)

A new node `Type 'A'` is inserted after `current`. The `current` pointer moves forward.

```mermaid
graph LR
    HEAD["HEAD"]
    A["Type 'A' ← current"]

    HEAD <--> A

    style A fill:#4CAF50,color:#fff,stroke:#388E3C,stroke-width:2px
    style HEAD fill:#9E9E9E,color:#fff,stroke:#757575
```

### Step 3 — User Types "B"

```mermaid
graph LR
    HEAD["HEAD"]
    A["Type 'A'"]
    B["Type 'B' ← current"]

    HEAD <--> A <--> B

    style B fill:#4CAF50,color:#fff,stroke:#388E3C,stroke-width:2px
    style HEAD fill:#9E9E9E,color:#fff,stroke:#757575
```

### Step 4 — User Types "C"

```mermaid
graph LR
    HEAD["HEAD"]
    A["Type 'A'"]
    B["Type 'B'"]
    C["Type 'C' ← current"]

    HEAD <--> A <--> B <--> C

    style C fill:#4CAF50,color:#fff,stroke:#388E3C,stroke-width:2px
    style HEAD fill:#9E9E9E,color:#fff,stroke:#757575
```

### Step 5 — Undo (Ctrl+Z)

`current` moves one node backward. The `undo()` method of `Type 'C'` is called,
removing 'C' from the document. The node **remains in the list** so it can be redone.

```mermaid
graph LR
    HEAD["HEAD"]
    A["Type 'A'"]
    B["Type 'B' ← current"]
    C["Type 'C'"]

    HEAD <--> A <--> B <--> C

    style B fill:#4CAF50,color:#fff,stroke:#388E3C,stroke-width:2px
    style C fill:#FFCDD2,color:#333,stroke:#E57373,stroke-dasharray:5 5
    style HEAD fill:#9E9E9E,color:#fff,stroke:#757575
```

> The dashed border on `Type 'C'` indicates it is in the *redo zone* — undone but still
> reachable.

### Step 6 — Redo (Ctrl+Y)

`current` moves one node forward. The `execute()` method of `Type 'C'` is called,
re-inserting 'C' into the document.

```mermaid
graph LR
    HEAD["HEAD"]
    A["Type 'A'"]
    B["Type 'B'"]
    C["Type 'C' ← current"]

    HEAD <--> A <--> B <--> C

    style C fill:#4CAF50,color:#fff,stroke:#388E3C,stroke-width:2px
    style HEAD fill:#9E9E9E,color:#fff,stroke:#757575
```

### Step 7 — Undo Twice, Then Type "D" (Branch Truncation)

The user undoes twice (back to 'A'), then types 'D'. Nodes `Type 'B'` and `Type 'C'` are
**discarded** — the redo branch is truncated.

**After two undos:**

```mermaid
graph LR
    HEAD["HEAD"]
    A["Type 'A' ← current"]
    B["Type 'B'"]
    C["Type 'C'"]

    HEAD <--> A <--> B <--> C

    style A fill:#4CAF50,color:#fff,stroke:#388E3C,stroke-width:2px
    style B fill:#FFCDD2,color:#333,stroke:#E57373,stroke-dasharray:5 5
    style C fill:#FFCDD2,color:#333,stroke:#E57373,stroke-dasharray:5 5
    style HEAD fill:#9E9E9E,color:#fff,stroke:#757575
```

**After typing 'D' — B and C are gone:**

```mermaid
graph LR
    HEAD["HEAD"]
    A["Type 'A'"]
    D["Type 'D' ← current"]

    HEAD <--> A <--> D

    style D fill:#FF9800,color:#fff,stroke:#F57C00,stroke-width:2px
    style HEAD fill:#9E9E9E,color:#fff,stroke:#757575
```

### Step 8 — Edge Cases

| Scenario | Behaviour |
|----------|-----------|
| **Undo at the beginning** | `current` is at HEAD — nothing to undo. Return gracefully. |
| **Redo at the end** | `current.next` is `null` — nothing to redo. Return gracefully. |

```mermaid
graph LR
    HEAD["HEAD ← current (cannot undo)"]
    A["Type 'A'"]
    D["Type 'D' (cannot redo past here)"]

    HEAD <--> A <--> D

    style HEAD fill:#F44336,color:#fff,stroke:#D32F2F,stroke-width:2px
```

---

## 📊 Complexity Analysis

### Time & Space Complexity

| Operation | Time Complexity | Explanation |
|-----------|:-:|---|
| **Execute (new action)** | **O(1)** | Insert node after `current`, repoint pointers |
| **Undo** | **O(1)** | Move `current` backward, call `undo()` |
| **Redo** | **O(1)** | Move `current` forward, call `execute()` |
| **Clear history** | **O(n)** | Must traverse and free all nodes |

| Resource | Complexity | Notes |
|----------|:-:|---|
| **Space** | **O(n)** | One node per action, where *n* is the number of stored actions |

### Comparison with Stack-Based Approach

| Feature | Doubly Linked List | Two-Stack Approach |
|---------|:-:|:-:|
| Undo | O(1) | O(1) |
| Redo | O(1) | O(1) |
| New action after undo | O(1) — repoint `next` | O(1) — clear redo stack |
| Bidirectional traversal | ✅ Native | ❌ Requires transferring between stacks |
| History limit enforcement | ✅ O(1) remove from head | ⚠️ O(n) for array-backed stacks |
| Memory overhead per node | Higher (two pointers) | Lower (one pointer per stack) |
| Implementation complexity | Moderate | Simple |

> **Verdict:** The doubly linked list approach is slightly more memory-heavy per node but
> offers superior flexibility — especially when enforcing a maximum history size or
> implementing features like history branching.

---

## 💻 Implementations

This project provides three idiomatic implementations of the same algorithm:

| Language | Directory | Highlights |
|----------|-----------|------------|
| 🐍 **Python** | [`python/`](python/) | Type hints, dataclasses, `unittest` tests |
| 🟨 **JavaScript** | [`javascript/`](javascript/) | ES6 classes, Jest tests |
| ⚙️ **C** | [`c/`](c/) | Manual memory management, `assert`-based tests |

Each implementation includes:
- A `Command` interface / base class
- A `UndoRedoManager` backed by a doubly linked list
- A concrete `TypeCharacterCommand` example
- A test suite

See the [Getting Started](#-getting-started) section for run instructions.

---

## 🔄 Alternative Approaches

### 1. Stack-Based Undo/Redo (Two Stacks)

The classic approach uses an **undo stack** and a **redo stack**:

```text
UNDO STACK          REDO STACK
┌──────────┐       ┌──────────┐
│ Action C │       │          │
│ Action B │       │          │
│ Action A │       │          │
└──────────┘       └──────────┘

After Undo:
┌──────────┐       ┌──────────┐
│ Action B │       │ Action C │
│ Action A │       │          │
└──────────┘       └──────────┘
```

**Pros:** Simple to implement.
**Cons:** No bidirectional traversal, enforcing history limits is clunky with
array-backed stacks.

### 2. Tree-Based Undo (Branching History)

Used by editors like **Vim** (`g-` / `g+` and the `:undotree` plugin). Instead of
discarding the redo branch on a new action, the tree **forks**:

```mermaid
graph TD
    ROOT["Initial State"]
    A["Type 'A'"]
    B["Type 'B'"]
    C["Type 'C'"]
    D["Type 'D' (branch)"]

    ROOT --> A --> B --> C
    A --> D

    style D fill:#FF9800,color:#fff,stroke:#F57C00,stroke-width:2px
```

**Pros:** No history is ever lost.
**Cons:** Significantly more complex; UI must expose branching to the user.

### 3. Persistent Data Structures

Functional languages often use **persistent (immutable) data structures** where every
modification produces a new version sharing most of its structure with the previous
version. Undo is simply referencing an older version.

**Pros:** Thread-safe by default, elegant.
**Cons:** Higher memory overhead, garbage-collection dependent.

---

## 📁 Project Structure

```
linked-list-undo-redo/
├── README.md                    # You are here
├── LICENSE                      # MIT License
├── CONTRIBUTING.md              # Contribution guidelines
├── .gitignore                   # Ignore rules for Python / JS / C
│
├── docs/
│   ├── THEORY.md                # Deep-dive into theory & data structures
│   └── VISUAL_GUIDE.md          # Step-by-step Mermaid visual walkthrough
│
├── python/
│   ├── undo_redo.py             # Python implementation
│   └── test_undo_redo.py        # Unit tests (unittest)
│
├── javascript/
│   ├── undoRedo.js              # JavaScript implementation (ES6)
│   └── undoRedo.test.js         # Tests (Jest)
│
└── c/
    ├── undo_redo.h              # Header file
    ├── undo_redo.c              # C implementation
    ├── main.c                   # Test driver
    └── Makefile                 # Build configuration
```

---

## 🚀 Getting Started

### Prerequisites

| Language | Requirement |
|----------|-------------|
| Python | Python 3.10+ |
| JavaScript | Node.js 18+ and npm |
| C | GCC or Clang with C11 support, Make |

### Running the Python Implementation

```bash
cd python/

# Run the example
python undo_redo.py

# Run the tests
python -m unittest test_undo_redo.py -v
```

### Running the JavaScript Implementation

```bash
cd javascript/

# Install dependencies (Jest)
npm install

# Run the example
node undoRedo.js

# Run the tests
npx jest
```

### Running the C Implementation

```bash
cd c/

# Build
make

# Run the test driver
./undo_redo

# Clean build artifacts
make clean
```

---

## 🤝 Contributing & License

Contributions are welcome! Please read the [Contributing Guide](CONTRIBUTING.md) before
submitting a pull request.

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for
details.

---

<p align="center">
  Made with ❤️ for developers who want to understand Undo/Redo from the ground up.
</p>
]]>
