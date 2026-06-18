/**
 * @file undo_redo.h
 * @brief Undo/Redo Manager using a Doubly Linked List — C header.
 *
 * Declares structs and functions for managing an undo/redo history.
 * Every executed action is stored as a node in a doubly linked list.
 * A "current" pointer tracks the user's position for O(1) navigation.
 */

#ifndef UNDO_REDO_H
#define UNDO_REDO_H

#include <stddef.h>  /* size_t  */
#include <time.h>    /* time_t  */

/* -----------------------------------------------------------------------
 * ActionType
 * ----------------------------------------------------------------------- */

/**
 * Enumeration of supported action types.
 */
typedef enum {
    ACTION_INSERT  = 0,
    ACTION_DELETE  = 1,
    ACTION_REPLACE = 2,
    ACTION_FORMAT  = 3,
    ACTION_CUSTOM  = 4,
} ActionType;

/**
 * Return a human-readable name for an ActionType.
 */
const char *action_type_name(ActionType type);

/* -----------------------------------------------------------------------
 * Action
 * ----------------------------------------------------------------------- */

/**
 * A single undoable/redoable command.
 *
 * @note The `data` field is a heap-allocated C string.  Ownership is
 *       transferred to the Node that holds this Action.
 */
typedef struct {
    ActionType  type;       /**< Kind of operation.                   */
    char       *data;       /**< Heap-allocated description / payload.*/
    time_t      timestamp;  /**< When the action was created.         */
} Action;

/**
 * Allocate and initialise a new Action.
 *
 * @param type       Action type.
 * @param data       Null-terminated string (will be copied).
 * @return           Pointer to a heap-allocated Action, or NULL on failure.
 */
Action *action_create(ActionType type, const char *data);

/**
 * Free an Action and its owned data string.
 */
void action_free(Action *action);

/* -----------------------------------------------------------------------
 * Node (doubly linked list)
 * ----------------------------------------------------------------------- */

/**
 * A node in the doubly linked list.
 */
typedef struct Node {
    Action       *action;   /**< Owned action.                        */
    struct Node  *prev;     /**< Previous node (or NULL).             */
    struct Node  *next;     /**< Next node (or NULL).                 */
} Node;

/**
 * Allocate a new Node that owns the given Action.
 */
Node *node_create(Action *action);

/**
 * Free a single Node **and** its owned Action.
 */
void node_free(Node *node);

/* -----------------------------------------------------------------------
 * UndoRedoManager
 * ----------------------------------------------------------------------- */

/**
 * Manages an undo/redo history backed by a doubly linked list.
 *
 * The list starts with a sentinel head node (never removed).
 */
typedef struct {
    Node   *head;       /**< Sentinel head node.                       */
    Node   *tail;       /**< Last real node (or sentinel).             */
    Node   *current;    /**< Most-recently-applied node (or NULL).     */
    size_t  size;       /**< Number of real actions stored.            */
    size_t  max_size;   /**< 0 = unlimited, otherwise cap.            */
} UndoRedoManager;

/**
 * Create and initialise an UndoRedoManager.
 *
 * @param max_size  Maximum history length, or 0 for unlimited.
 * @return          Heap-allocated manager, or NULL on failure.
 */
UndoRedoManager *manager_create(size_t max_size);

/**
 * Free the manager and **all** nodes (including their actions).
 */
void manager_free(UndoRedoManager *mgr);

/**
 * Execute an action and append it to the history.
 *
 * - Truncates any redo branch beyond `current`.
 * - Evicts the oldest action when `max_size` is exceeded.
 * - Ownership of `action` is transferred to the manager.
 *
 * @return 0 on success, -1 on allocation failure.
 */
int manager_execute(UndoRedoManager *mgr, Action *action);

/**
 * Undo the current action.
 *
 * @return Pointer to the undone Action (still owned by the manager),
 *         or NULL if there is nothing to undo.
 */
Action *manager_undo(UndoRedoManager *mgr);

/**
 * Redo the next action.
 *
 * @return Pointer to the redone Action (still owned by the manager),
 *         or NULL if there is nothing to redo.
 */
Action *manager_redo(UndoRedoManager *mgr);

/** @return Non-zero if there is something to undo. */
int manager_can_undo(const UndoRedoManager *mgr);

/** @return Non-zero if there is something to redo. */
int manager_can_redo(const UndoRedoManager *mgr);

/**
 * Return the action at the current pointer.
 * @return Action pointer or NULL.
 */
Action *manager_get_current(const UndoRedoManager *mgr);

/**
 * Remove all actions and reset the manager to its initial state.
 */
void manager_clear(UndoRedoManager *mgr);

/**
 * Print the linked-list structure to stdout for debugging.
 */
void manager_print(const UndoRedoManager *mgr);

#endif /* UNDO_REDO_H */
