/**
 * @file undo_redo.c
 * @brief Undo/Redo Manager — C implementation.
 *
 * This file implements the doubly-linked-list-based undo/redo manager
 * declared in undo_redo.h.  Every function documents the pointer
 * manipulations step by step so that the logic is easy to follow.
 */

#include "undo_redo.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* -----------------------------------------------------------------------
 * action_type_name
 * ----------------------------------------------------------------------- */

const char *action_type_name(ActionType type) {
    switch (type) {
        case ACTION_INSERT:  return "INSERT";
        case ACTION_DELETE:  return "DELETE";
        case ACTION_REPLACE: return "REPLACE";
        case ACTION_FORMAT:  return "FORMAT";
        case ACTION_CUSTOM:  return "CUSTOM";
        default:             return "UNKNOWN";
    }
}

/* -----------------------------------------------------------------------
 * Action helpers
 * ----------------------------------------------------------------------- */

Action *action_create(ActionType type, const char *data) {
    Action *a = (Action *)malloc(sizeof(Action));
    if (!a) return NULL;

    a->type      = type;
    a->timestamp = time(NULL);

    if (data) {
        /* Allocate and copy the data string. */
        size_t len = strlen(data) + 1;
        a->data = (char *)malloc(len);
        if (!a->data) {
            free(a);
            return NULL;
        }
        memcpy(a->data, data, len);
    } else {
        a->data = NULL;
    }

    return a;
}

void action_free(Action *action) {
    if (!action) return;
    free(action->data);   /* safe even if NULL */
    free(action);
}

/* -----------------------------------------------------------------------
 * Node helpers
 * ----------------------------------------------------------------------- */

Node *node_create(Action *action) {
    Node *n = (Node *)malloc(sizeof(Node));
    if (!n) return NULL;

    n->action = action;
    n->prev   = NULL;
    n->next   = NULL;
    return n;
}

void node_free(Node *node) {
    if (!node) return;
    action_free(node->action);
    free(node);
}

/* -----------------------------------------------------------------------
 * Internal: truncate every node after `after`
 *
 * Walk the chain starting at `after->next` and free each node.
 * Update `mgr->tail` to point to `after`, and set `after->next = NULL`.
 * ----------------------------------------------------------------------- */

static void truncate_after(UndoRedoManager *mgr, Node *after) {
    Node *cur = after->next;
    while (cur) {
        Node *nxt = cur->next;  /* save next before freeing */

        /* Detach and free the node. */
        cur->prev = NULL;
        cur->next = NULL;
        node_free(cur);
        mgr->size--;

        cur = nxt;
    }
    after->next = NULL;
    mgr->tail   = after;
}

/* -----------------------------------------------------------------------
 * Internal: evict the oldest (first real) node
 *
 * The first real node is `head->next`.  Re-link the sentinel to skip it,
 * then free the evicted node.
 * ----------------------------------------------------------------------- */

static void evict_oldest(UndoRedoManager *mgr) {
    Node *oldest = mgr->head->next;
    if (!oldest) return;

    /* If current points at the node being evicted, reset it. */
    if (mgr->current == oldest) {
        mgr->current = NULL;
    }

    /* Re-link: sentinel.next  →  oldest.next */
    mgr->head->next = oldest->next;

    if (oldest->next) {
        /* oldest.next.prev  →  sentinel */
        oldest->next->prev = mgr->head;
    } else {
        /* The list is now empty (only sentinel remains). */
        mgr->tail = mgr->head;
    }

    oldest->prev = NULL;
    oldest->next = NULL;
    node_free(oldest);
    mgr->size--;
}

/* -----------------------------------------------------------------------
 * UndoRedoManager public API
 * ----------------------------------------------------------------------- */

UndoRedoManager *manager_create(size_t max_size) {
    UndoRedoManager *mgr = (UndoRedoManager *)malloc(sizeof(UndoRedoManager));
    if (!mgr) return NULL;

    /* Create the sentinel head node with a dummy action. */
    Action *sentinel_action = action_create(ACTION_CUSTOM, "__sentinel__");
    if (!sentinel_action) {
        free(mgr);
        return NULL;
    }

    Node *sentinel = node_create(sentinel_action);
    if (!sentinel) {
        action_free(sentinel_action);
        free(mgr);
        return NULL;
    }

    mgr->head     = sentinel;
    mgr->tail     = sentinel;
    mgr->current  = NULL;
    mgr->size     = 0;
    mgr->max_size = max_size;

    return mgr;
}

void manager_free(UndoRedoManager *mgr) {
    if (!mgr) return;

    /* Walk the entire list (including sentinel) and free every node. */
    Node *cur = mgr->head;
    while (cur) {
        Node *nxt = cur->next;
        node_free(cur);
        cur = nxt;
    }

    free(mgr);
}

int manager_execute(UndoRedoManager *mgr, Action *action) {
    if (!mgr || !action) return -1;

    Node *new_node = node_create(action);
    if (!new_node) return -1;

    /*
     * Truncate the redo branch.
     *
     * If current == NULL we have undone everything, so truncate after the
     * sentinel.  Otherwise truncate after current.
     */
    if (mgr->current == NULL) {
        truncate_after(mgr, mgr->head);
    } else {
        truncate_after(mgr, mgr->current);
    }

    /*
     * Append the new node at the tail.
     *
     *   tail.next  →  new_node
     *   new_node.prev  →  tail
     *   tail  →  new_node
     *   current  →  new_node
     */
    mgr->tail->next = new_node;
    new_node->prev  = mgr->tail;
    mgr->tail       = new_node;
    mgr->current    = new_node;
    mgr->size++;

    /* Honour max_size by evicting the oldest action(s). */
    if (mgr->max_size > 0) {
        while (mgr->size > mgr->max_size) {
            evict_oldest(mgr);
        }
    }

    return 0;
}

Action *manager_undo(UndoRedoManager *mgr) {
    if (!mgr || !manager_can_undo(mgr)) return NULL;

    Action *undone = mgr->current->action;

    /*
     * Move current backward.  If prev is the sentinel, set current to NULL
     * (meaning "before the first action").
     */
    if (mgr->current->prev == mgr->head) {
        mgr->current = NULL;
    } else {
        mgr->current = mgr->current->prev;
    }

    return undone;
}

Action *manager_redo(UndoRedoManager *mgr) {
    if (!mgr || !manager_can_redo(mgr)) return NULL;

    if (mgr->current == NULL) {
        /* We are before the first action — redo to the first real node. */
        mgr->current = mgr->head->next;
    } else {
        mgr->current = mgr->current->next;
    }

    return mgr->current->action;
}

int manager_can_undo(const UndoRedoManager *mgr) {
    return mgr && mgr->current != NULL;
}

int manager_can_redo(const UndoRedoManager *mgr) {
    if (!mgr) return 0;
    if (mgr->current == NULL) {
        return mgr->head->next != NULL;
    }
    return mgr->current->next != NULL;
}

Action *manager_get_current(const UndoRedoManager *mgr) {
    if (!mgr || !mgr->current) return NULL;
    return mgr->current->action;
}

void manager_clear(UndoRedoManager *mgr) {
    if (!mgr) return;
    truncate_after(mgr, mgr->head);
    mgr->current = NULL;
}

void manager_print(const UndoRedoManager *mgr) {
    if (!mgr) {
        printf("UndoRedoManager: (null)\n");
        return;
    }

    printf("UndoRedoManager(size=%zu):\n", mgr->size);
    Node *node = mgr->head->next;
    if (!node) {
        printf("  (empty)\n");
        return;
    }

    while (node) {
        const char *marker = (node == mgr->current) ? " <-- current" : "";
        printf("  [%s: \"%s\"]%s\n",
               action_type_name(node->action->type),
               node->action->data ? node->action->data : "(null)",
               marker);
        node = node->next;
    }
}
