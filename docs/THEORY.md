<![CDATA[# 📖 Theoretical Deep-Dive: Undo/Redo with Doubly Linked Lists

> This document provides a rigorous exploration of the data structures, design patterns,
> and engineering considerations behind the Undo/Redo system implemented in this project.

---

## Table of Contents

- [The Command Design Pattern](#-the-command-design-pattern)
  - [Intent](#intent)
  - [UML Structure](#uml-structure)
  - [Participants](#participants)
  - [Applicability to Undo/Redo](#applicability-to-undoredo)
- [Doubly Linked List Internals](#-doubly-linked-list-internals)
  - [Node Structure](#node-structure)
  - [Pointer Management](#pointer-management)
  - [Sentinel Nodes](#sentinel-nodes)
- [Memory Management Considerations](#-memory-management-considerations)
- [Thread Safety Considerations](#-thread-safety-considerations)
- [History Size Limiting Strategies](#-history-size-limiting-strategies)
- [Comparison: Linked List vs Stack vs Tree](#-comparison-linked-list-vs-stack-vs-tree)
- [Formal Complexity Analysis](#-formal-complexity-analysis)
- [References](#-references)

---

## 🎯 The Command Design Pattern

### Intent

> *Encapsulate a request as an object, thereby letting you parameterise clients with
> different requests, queue or log requests, and support undoable operations.*
>
> — Gamma, Helm, Johnson, Vlissides. *Design Patterns: Elements of Reusable
> Object-Oriented Software* (1994), p. 233.

The Command Pattern transforms a function call into a **tangible object** with its own
lifecycle. This is the foundational pattern that makes Undo/Redo architecturally clean.

### UML Structure

```mermaid
classDiagram
    class Invoker {
        -history: UndoRedoManager
        +executeCommand(cmd: Command)
        +undo()
        +redo()
    }

    class Command {
        <<interface>>
        +execute()*
        +undo()*
    }

    class TypeCharacterCommand {
        -document: Document
        -character: char
        -position: int
        +execute()
        +undo()
    }

    class DeleteCharacterCommand {
        -document: Document
        -character: char
        -position: int
        +execute()
        +undo()
    }

    class FormatTextCommand {
        -document: Document
        -range: Range
        -oldFormat: Format
        -newFormat: Format
        +execute()
        +undo()
    }

    class Document {
        -content: string
        +insertChar(pos, char)
        +deleteChar(pos)
        +applyFormat(range, format)
    }

    class UndoRedoManager {
        -head: Node
        -current: Node
        -size: int
        +execute(cmd: Command)
        +undo(): bool
        +redo(): bool
        +canUndo(): bool
        +canRedo(): bool
        +clear()
    }

    Invoker --> UndoRedoManager
    Invoker --> Command
    Command <|.. TypeCharacterCommand
    Command <|.. DeleteCharacterCommand
    Command <|.. FormatTextCommand
    TypeCharacterCommand --> Document
    DeleteCharacterCommand --> Document
    FormatTextCommand --> Document
    UndoRedoManager o-- Command : stores
```

### Participants

| Participant | Role |
|-------------|------|
| **Command** | Declares the interface (`execute`, `undo`) |
| **ConcreteCommand** | Implements `execute` and `undo` for a specific action; stores all data needed to reverse the action |
| **Invoker** | Asks the command to carry out the request; manages the history |
| **Receiver** | Knows how to perform the operations (e.g., the document model) |
| **UndoRedoManager** | Maintains the doubly linked list of commands and the `current` pointer |

### Applicability to Undo/Redo

The Command Pattern is ideal for Undo/Redo because:

1. **Encapsulation** — Each action carries its own reversal logic.
2. **Uniformity** — All commands share the same interface, so the manager does not need to
   know what specific action it is undoing.
3. **Composability** — Macro commands (compound operations) can be built by grouping
   multiple commands into one.
4. **Serializability** — Commands can be serialized to disk for crash recovery or
   collaborative editing.

---

## 🔗 Doubly Linked List Internals

### Node Structure

Each node in the history list contains three fields:

```
┌──────────────────────────────────────┐
│              Node                     │
├──────────────────────────────────────┤
│  command : Command                    │
│  prev    : Node | null                │
│  next    : Node | null                │
└──────────────────────────────────────┘
```

In code (pseudocode):

```
class Node:
    command: Command
    prev:    Node?
    next:    Node?
```

The `command` field holds a reference (or pointer) to the Command object. The `prev` and
`next` fields link to the neighbouring nodes, enabling O(1) bidirectional traversal.

### Pointer Management

There are three critical pointer operations:

#### 1. Insert After Current

When a new action is executed:

```
BEFORE:                           AFTER:
... ←→ [current] ←→ [X] ←→ ...  ... ←→ [current] ←→ [NEW]
                                          (old X and beyond are freed)
```

```
procedure insertAfterCurrent(newNode):
    // Discard the redo branch
    discardFrom(current.next)

    // Wire the new node
    newNode.prev    = current
    newNode.next    = null
    current.next    = newNode

    // Advance the pointer
    current         = newNode
```

#### 2. Move Backward (Undo)

```
procedure undo():
    if current == head:
        return false          // Nothing to undo

    current.command.undo()
    current = current.prev
    return true
```

#### 3. Move Forward (Redo)

```
procedure redo():
    if current.next == null:
        return false          // Nothing to redo

    current = current.next
    current.command.execute()
    return true
```

### Sentinel Nodes

The implementation uses a **sentinel HEAD node** — a dummy node at the beginning of the
list that simplifies boundary conditions:

```mermaid
graph LR
    HEAD["HEAD (sentinel)"]
    A["Command A"]
    B["Command B"]
    C["Command C"]

    HEAD <--> A <--> B <--> C

    style HEAD fill:#9E9E9E,color:#fff,stroke:#757575
```

**Benefits of a sentinel node:**

| Without Sentinel | With Sentinel |
|------------------|---------------|
| Must check `if current == null` before undo | `current` always points to a valid node |
| Special-case insertion at empty list | Insertion logic is uniform |
| More branches in every operation | Cleaner, less error-prone code |

---

## 💾 Memory Management Considerations

### Garbage-Collected Languages (Python, JavaScript, Java)

In GC-managed runtimes, discarding the redo branch is as simple as setting
`current.next = null`. The garbage collector will reclaim the orphaned chain of nodes
once all references are dropped.

**Caveat:** If commands hold references to large objects (e.g., image bitmaps), they may
linger in memory until the next GC cycle. Consider explicitly nullifying large references
inside the command's cleanup logic.

### Manual Memory Management (C, C++, Rust)

In C, you must **manually traverse and free** the discarded redo chain:

```c
void discard_from(Node* node) {
    while (node != NULL) {
        Node* next = node->next;
        free_command(node->command);  // Free the command payload
        free(node);                   // Free the node itself
        node = next;
    }
}
```

**Common pitfalls:**

| Pitfall | Consequence | Prevention |
|---------|-------------|------------|
| Forgetting to free the command payload | Memory leak | Always pair `malloc` with `free` |
| Using a freed node's `next` pointer | Use-after-free / undefined behaviour | Save `next` before freeing |
| Double-freeing a node | Heap corruption | Set pointers to `NULL` after freeing |

### Memory Overhead Per Node

| Component | Typical Size (64-bit system) |
|-----------|:--:|
| `prev` pointer | 8 bytes |
| `next` pointer | 8 bytes |
| `command` pointer | 8 bytes |
| Node struct alignment/padding | 0–8 bytes |
| **Total per node** | **~24–32 bytes** + command payload |

---

## 🔒 Thread Safety Considerations

Undo/Redo is typically invoked from the **main/UI thread**, but in some architectures
(collaborative editing, background auto-save), concurrent access is possible.

### Potential Race Conditions

| Scenario | Risk |
|----------|------|
| Thread A executes a command while Thread B calls undo | `current` pointer corruption |
| Thread A truncates redo branch while Thread B reads it | Use-after-free or stale reads |
| Concurrent execute calls | Lost commands, corrupted list |

### Mitigation Strategies

#### 1. Mutex / Lock

The simplest approach — wrap all public methods in a lock:

```
class ThreadSafeUndoRedoManager:
    lock: Mutex

    procedure execute(cmd):
        lock.acquire()
        try:
            // ... normal execute logic
        finally:
            lock.release()
```

**Pros:** Simple, correct.
**Cons:** Serialises all operations; contention under high concurrency.

#### 2. Read-Write Lock

Allow multiple concurrent reads (`canUndo`, `canRedo`) but exclusive writes (`execute`,
`undo`, `redo`):

```
lock: RWLock

procedure canUndo():              procedure execute(cmd):
    lock.readLock()                    lock.writeLock()
    result = (current != head)         // ... mutate list
    lock.readUnlock()                  lock.writeUnlock()
    return result
```

#### 3. Single-Threaded Event Loop (JavaScript Pattern)

In JavaScript, the event loop guarantees single-threaded execution of synchronous code.
Undo/Redo operations are inherently safe as long as they are not split across `await`
boundaries.

#### 4. Immutable Command History (Functional Approach)

Use a persistent linked list where undo produces a **new** list reference. No mutation
means no races. This is common in languages like Clojure and Haskell.

---

## 📏 History Size Limiting Strategies

Unbounded history can consume arbitrary memory. Production systems usually enforce a
**maximum history size**.

### Strategy 1: Count-Based Limit

Maintain a `size` counter. When `size > maxSize`, remove the **oldest node** (the one
after HEAD):

```
procedure enforceLimit():
    while size > maxSize:
        oldest = head.next
        head.next = oldest.next
        if oldest.next != null:
            oldest.next.prev = head
        free(oldest)
        size -= 1
```

This is **O(1)** per removal because we always remove from the head of the list — a key
advantage of the linked list over an array-backed stack.

### Strategy 2: Memory-Based Limit

Each command reports its memory footprint. The manager tracks total memory and evicts the
oldest commands when the budget is exceeded.

```
procedure execute(cmd):
    // ... insert node ...
    totalMemory += cmd.memorySize()

    while totalMemory > memoryBudget:
        evictOldest()
```

### Strategy 3: Time-Based Expiry

Commands are timestamped. A periodic sweep removes commands older than a threshold (e.g.,
discard actions older than 30 minutes).

### Strategy Comparison

| Strategy | Granularity | Complexity | Best For |
|----------|-------------|:--:|----------|
| Count-based | Action count | O(1) eviction | Most applications |
| Memory-based | Bytes | O(1) eviction | Memory-constrained environments |
| Time-based | Wall-clock time | O(k) sweep | Long-running sessions |

---

## 📊 Comparison: Linked List vs Stack vs Tree

| Feature | Doubly Linked List | Two Stacks | Undo Tree |
|---------|:-:|:-:|:-:|
| **Undo** | O(1) | O(1) | O(1) |
| **Redo** | O(1) | O(1) | O(1) |
| **Execute** | O(1) | O(1) | O(1) |
| **Branch truncation** | O(k)* | O(k)* | N/A (branches preserved) |
| **History limit (evict oldest)** | O(1) | O(n)** | O(1) |
| **Bidirectional traversal** | ✅ | ❌ | ✅ |
| **Preserves all branches** | ❌ | ❌ | ✅ |
| **Memory per action** | ~24 bytes + cmd | ~8 bytes + cmd | ~32 bytes + cmd |
| **Implementation complexity** | Moderate | Low | High |
| **Used by** | Most editors | Simple apps | Vim, Emacs |

\* *Where k is the number of discarded redo actions.*
\*\* *Array-backed stacks require O(n) to remove from the bottom.*

---

## 📐 Formal Complexity Analysis

### Theorem: All Core Operations Are O(1) Amortised

**Claim:** `execute`, `undo`, and `redo` each run in O(1) amortised time, excluding the
cost of the command's own `execute()` / `undo()` methods.

---

#### Proof for `undo()`

```
procedure undo():
    if current == head: return false   // O(1) comparison
    current.command.undo()             // Delegated cost — excluded
    current = current.prev             // O(1) pointer reassignment
    return true
```

All operations are constant-time pointer comparisons or assignments.
**∴ T_undo = O(1).** ∎

---

#### Proof for `redo()`

```
procedure redo():
    if current.next == null: return false   // O(1)
    current = current.next                 // O(1)
    current.command.execute()              // Delegated — excluded
    return true
```

**∴ T_redo = O(1).** ∎

---

#### Proof for `execute()` (Amortised)

The execute operation consists of two phases:

1. **Truncation** — discard the redo branch: O(k) where k = number of nodes discarded.
2. **Insertion** — insert the new node after `current`: O(1).

At first glance, truncation appears to be O(k), making execute non-constant. However,
using **amortised analysis** (aggregate method):

> Every node is inserted exactly once and discarded at most once. Over a sequence of *n*
> operations, the total number of insertions is *n* and the total number of discards is
> at most *n* (since you cannot discard a node that was never inserted). Therefore, the
> total work across all operations is at most *2n*.

The **amortised cost per operation** is:

$$
T_{\text{execute, amortised}} = \frac{2n}{n} = O(1)
$$

Alternatively, using the **banker's method**: assign each newly inserted node a credit of
1. When the node is later discarded, spend that credit. No operation ever needs to "pay"
more than O(1) at insertion time.

**∴ T_execute = O(1) amortised.** ∎

---

#### Space Complexity

The manager stores at most *n* nodes, where *n* is the number of actions executed minus
the number of actions discarded. In the worst case (no truncation), space is O(n).

**∴ S = O(n).** ∎

---

## 📚 References

### Books

1. **Gamma, E., Helm, R., Johnson, R., Vlissides, J.** (1994). *Design Patterns:
   Elements of Reusable Object-Oriented Software*. Addison-Wesley. — Chapter 5:
   Command Pattern, pp. 233–242.

2. **Cormen, T. H., Leiserson, C. E., Rivest, R. L., Stein, C.** (2009). *Introduction
   to Algorithms* (3rd ed.). MIT Press. — Chapter 10: Elementary Data Structures
   (Linked Lists), pp. 236–241; Chapter 17: Amortised Analysis, pp. 451–473.

3. **Sedgewick, R., Wayne, K.** (2011). *Algorithms* (4th ed.). Addison-Wesley. —
   Section 1.3: Linked Lists.

4. **Freeman, E., Robson, E.** (2020). *Head First Design Patterns* (2nd ed.).
   O'Reilly Media. — Chapter 6: The Command Pattern.

### Papers & Articles

5. **Berlage, T.** (1994). "A Selective Undo Mechanism for Graphical User Interfaces
   Based on Command Objects." *ACM Transactions on Computer-Human Interaction*,
   1(3), 269–294.

6. **Abowd, G. D., Dix, A. J.** (1992). "Giving Undo Attention." *Interacting with
   Computers*, 4(3), 317–342.

7. **Edwards, W. K., Igarashi, T., LaMarca, A., Mynatt, E. D.** (2000). "A Temporal
   Model for Multi-Level Undo and Redo." *Proceedings of the 13th Annual ACM
   Symposium on User Interface Software and Technology (UIST '00)*, pp. 31–40.

### Online Resources

8. **Refactoring Guru** — Command Pattern.
   https://refactoring.guru/design-patterns/command

9. **Visualgo** — Linked List Visualisation.
   https://visualgo.net/en/list

10. **Wikipedia** — Undo.
    https://en.wikipedia.org/wiki/Undo

---

*Return to the [main README](../README.md) or explore the [Visual Guide](VISUAL_GUIDE.md).*
]]>
