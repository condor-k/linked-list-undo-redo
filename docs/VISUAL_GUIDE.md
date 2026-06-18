<![CDATA[# 🎨 Visual Guide: Undo/Redo in Action

> A complete, diagram-driven walkthrough of the Undo/Redo system using a text editor
> scenario. Every diagram is rendered with Mermaid — no external images required.

---

## The Scenario

Imagine a minimal text editor. The user will:

1. Type the character **H**
2. Type the character **e**
3. Type the character **l**
4. Type the character **l**
5. Type the character **o**
6. Undo three times (removing **o**, **l**, **l**)
7. Redo once (restoring the first **l**)
8. Type a new character **p** (truncating the redo branch)

The document state and the internal linked list are shown after each step.

---

## Diagram 1 — Initial State

The history is empty. The list contains only the sentinel **HEAD** node. The `current`
pointer sits on HEAD, indicating that no action has been performed yet.

**Document:** *(empty)*

```mermaid
graph LR
    HEAD["HEAD ← current"]

    style HEAD fill:#78909C,color:#fff,stroke:#546E7A,stroke-width:2px
```

> [!NOTE]
> The HEAD node is a sentinel — it does not represent any action. It exists solely to
> simplify pointer logic and eliminate null-checks at the beginning of the list.

---

## Diagram 2 — Type "H"

The user presses the **H** key. A `TypeCharacter('H')` command is created, executed, and
inserted into the list after `current`. The `current` pointer advances to the new node.

**Document:** `H`

```mermaid
graph LR
    HEAD["HEAD"]
    H["Type 'H' ← current"]

    HEAD <--> H

    style H fill:#4CAF50,color:#fff,stroke:#388E3C,stroke-width:2px
    style HEAD fill:#78909C,color:#fff,stroke:#546E7A
```

---

## Diagram 3 — Type "e"

**Document:** `He`

```mermaid
graph LR
    HEAD["HEAD"]
    H["Type 'H'"]
    E["Type 'e' ← current"]

    HEAD <--> H <--> E

    style E fill:#4CAF50,color:#fff,stroke:#388E3C,stroke-width:2px
    style HEAD fill:#78909C,color:#fff,stroke:#546E7A
```

---

## Diagram 4 — Type "l" (first)

**Document:** `Hel`

```mermaid
graph LR
    HEAD["HEAD"]
    H["Type 'H'"]
    E["Type 'e'"]
    L1["Type 'l' ← current"]

    HEAD <--> H <--> E <--> L1

    style L1 fill:#4CAF50,color:#fff,stroke:#388E3C,stroke-width:2px
    style HEAD fill:#78909C,color:#fff,stroke:#546E7A
```

---

## Diagram 5 — Type "l" (second)

**Document:** `Hell`

```mermaid
graph LR
    HEAD["HEAD"]
    H["Type 'H'"]
    E["Type 'e'"]
    L1["Type 'l'"]
    L2["Type 'l' ← current"]

    HEAD <--> H <--> E <--> L1 <--> L2

    style L2 fill:#4CAF50,color:#fff,stroke:#388E3C,stroke-width:2px
    style HEAD fill:#78909C,color:#fff,stroke:#546E7A
```

---

## Diagram 6 — Type "o"

**Document:** `Hello`

```mermaid
graph LR
    HEAD["HEAD"]
    H["Type 'H'"]
    E["Type 'e'"]
    L1["Type 'l'"]
    L2["Type 'l'"]
    O["Type 'o' ← current"]

    HEAD <--> H <--> E <--> L1 <--> L2 <--> O

    style O fill:#4CAF50,color:#fff,stroke:#388E3C,stroke-width:2px
    style HEAD fill:#78909C,color:#fff,stroke:#546E7A
```

At this point the full word "Hello" has been typed. Five command nodes sit in the list.

---

## Diagram 7 — Undo ×1 (remove "o")

The user presses **Ctrl+Z**. The `undo()` method of `Type 'o'` is called, removing 'o'
from the document. `current` moves one node to the left. The `Type 'o'` node remains in
the list (shown with a dashed border) so that redo is possible.

**Document:** `Hell`

```mermaid
graph LR
    HEAD["HEAD"]
    H["Type 'H'"]
    E["Type 'e'"]
    L1["Type 'l'"]
    L2["Type 'l' ← current"]
    O["Type 'o'"]

    HEAD <--> H <--> E <--> L1 <--> L2 <--> O

    style L2 fill:#4CAF50,color:#fff,stroke:#388E3C,stroke-width:2px
    style O fill:#FFCDD2,color:#555,stroke:#E57373,stroke-dasharray:5 5
    style HEAD fill:#78909C,color:#fff,stroke:#546E7A
```

---

## Diagram 8 — Undo ×2 (remove second "l")

**Document:** `Hel`

```mermaid
graph LR
    HEAD["HEAD"]
    H["Type 'H'"]
    E["Type 'e'"]
    L1["Type 'l' ← current"]
    L2["Type 'l'"]
    O["Type 'o'"]

    HEAD <--> H <--> E <--> L1 <--> L2 <--> O

    style L1 fill:#4CAF50,color:#fff,stroke:#388E3C,stroke-width:2px
    style L2 fill:#FFCDD2,color:#555,stroke:#E57373,stroke-dasharray:5 5
    style O fill:#FFCDD2,color:#555,stroke:#E57373,stroke-dasharray:5 5
    style HEAD fill:#78909C,color:#fff,stroke:#546E7A
```

---

## Diagram 9 — Undo ×3 (remove first "l")

**Document:** `He`

```mermaid
graph LR
    HEAD["HEAD"]
    H["Type 'H'"]
    E["Type 'e' ← current"]
    L1["Type 'l'"]
    L2["Type 'l'"]
    O["Type 'o'"]

    HEAD <--> H <--> E <--> L1 <--> L2 <--> O

    style E fill:#4CAF50,color:#fff,stroke:#388E3C,stroke-width:2px
    style L1 fill:#FFCDD2,color:#555,stroke:#E57373,stroke-dasharray:5 5
    style L2 fill:#FFCDD2,color:#555,stroke:#E57373,stroke-dasharray:5 5
    style O fill:#FFCDD2,color:#555,stroke:#E57373,stroke-dasharray:5 5
    style HEAD fill:#78909C,color:#fff,stroke:#546E7A
```

Three characters have been undone. The redo zone now contains three nodes
(`l`, `l`, `o`). The document reads `He`.

> [!TIP]
> The **redo zone** is everything to the right of `current`. These nodes are still in the
> list and can be re-applied by pressing Ctrl+Y.

---

## Diagram 10 — Redo ×1 (restore first "l")

The user presses **Ctrl+Y**. `current` advances one node to the right, and the
`execute()` method of `Type 'l'` is called, restoring the character.

**Document:** `Hel`

```mermaid
graph LR
    HEAD["HEAD"]
    H["Type 'H'"]
    E["Type 'e'"]
    L1["Type 'l' ← current"]
    L2["Type 'l'"]
    O["Type 'o'"]

    HEAD <--> H <--> E <--> L1 <--> L2 <--> O

    style L1 fill:#4CAF50,color:#fff,stroke:#388E3C,stroke-width:2px
    style L2 fill:#FFCDD2,color:#555,stroke:#E57373,stroke-dasharray:5 5
    style O fill:#FFCDD2,color:#555,stroke:#E57373,stroke-dasharray:5 5
    style HEAD fill:#78909C,color:#fff,stroke:#546E7A
```

---

## Diagram 11 — Type "p" (Branch Truncation)

Instead of continuing to redo, the user types a **new** character: **p**. This triggers
**branch truncation** — the entire redo zone (nodes `l` and `o`) is **discarded**, and the
new `Type 'p'` node is inserted after `current`.

**Step 1: Truncation — remove nodes after `current`:**

```mermaid
graph LR
    HEAD["HEAD"]
    H["Type 'H'"]
    E["Type 'e'"]
    L1["Type 'l' ← current"]
    L2["Type 'l' ✕"]
    O["Type 'o' ✕"]

    HEAD <--> H <--> E <--> L1 -.-> L2 -.-> O

    style L1 fill:#4CAF50,color:#fff,stroke:#388E3C,stroke-width:2px
    style L2 fill:#F44336,color:#fff,stroke:#D32F2F,stroke-dasharray:5 5
    style O fill:#F44336,color:#fff,stroke:#D32F2F,stroke-dasharray:5 5
    style HEAD fill:#78909C,color:#fff,stroke:#546E7A
```

**Step 2: Insertion — add the new node:**

```mermaid
graph LR
    HEAD["HEAD"]
    H["Type 'H'"]
    E["Type 'e'"]
    L1["Type 'l'"]
    P["Type 'p' ← current"]

    HEAD <--> H <--> E <--> L1 <--> P

    style P fill:#FF9800,color:#fff,stroke:#F57C00,stroke-width:2px
    style HEAD fill:#78909C,color:#fff,stroke:#546E7A
```

**Document:** `Help`

> [!IMPORTANT]
> Once the redo branch is truncated, those actions are **permanently lost** (in a linear
> undo model). This is the expected behaviour — the user chose a new path. If you need to
> preserve all branches, consider a **tree-based undo** model instead.

---

## Summary: Full Operation Timeline

The table below summarises every step, the linked list size, and the document state:

| Step | Action | Document | List Size | Redo Available |
|:--:|--------|----------|:-:|:-:|
| 0 | *(initial)* | *(empty)* | 0 | No |
| 1 | Type 'H' | `H` | 1 | No |
| 2 | Type 'e' | `He` | 2 | No |
| 3 | Type 'l' | `Hel` | 3 | No |
| 4 | Type 'l' | `Hell` | 4 | No |
| 5 | Type 'o' | `Hello` | 5 | No |
| 6 | Undo | `Hell` | 5 | Yes (1) |
| 7 | Undo | `Hel` | 5 | Yes (2) |
| 8 | Undo | `He` | 5 | Yes (3) |
| 9 | Redo | `Hel` | 5 | Yes (2) |
| 10 | Type 'p' | `Help` | 4 | No |

---

## Flow Diagram: Decision Logic

This diagram shows the internal decision tree that the `UndoRedoManager` follows for
each operation:

```mermaid
flowchart TD
    START["Operation Requested"] --> TYPE{What type?}

    TYPE -->|Execute| E1["Create command node"]
    E1 --> E2{"current.next != null?"}
    E2 -->|Yes| E3["Truncate redo branch"]
    E2 -->|No| E4["Skip truncation"]
    E3 --> E5["Insert node after current"]
    E4 --> E5
    E5 --> E6["current = new node"]
    E6 --> E7["Call command.execute()"]
    E7 --> DONE["✅ Done"]

    TYPE -->|Undo| U1{"current == HEAD?"}
    U1 -->|Yes| U2["⛔ Nothing to undo"]
    U1 -->|No| U3["Call current.command.undo()"]
    U3 --> U4["current = current.prev"]
    U4 --> DONE

    TYPE -->|Redo| R1{"current.next == null?"}
    R1 -->|Yes| R2["⛔ Nothing to redo"]
    R1 -->|No| R3["current = current.next"]
    R3 --> R4["Call current.command.execute()"]
    R4 --> DONE

    style DONE fill:#4CAF50,color:#fff
    style U2 fill:#F44336,color:#fff
    style R2 fill:#F44336,color:#fff
```

---

*Return to the [main README](../README.md) or read the [Theory Deep-Dive](THEORY.md).*
]]>
