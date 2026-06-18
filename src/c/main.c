/**
 * @file main.c
 * @brief Demo program for the doubly-linked-list Undo/Redo Manager.
 *
 * Simulates a simple text-editor workflow: insert, delete, replace,
 * then walk through undo/redo steps while printing the list state.
 *
 * Build:  make
 * Run:    ./undo_redo_demo
 */

#include <stdio.h>
#include "undo_redo.h"

/* -----------------------------------------------------------------------
 * Helper: print a step header
 * ----------------------------------------------------------------------- */

static void print_step(const char *label) {
    printf("\n");
    printf("============================================================\n");
    printf("  %s\n", label);
    printf("============================================================\n");
}

/* -----------------------------------------------------------------------
 * main
 * ----------------------------------------------------------------------- */

int main(void) {
    printf("+---------------------------------------------------------+\n");
    printf("|   Linked-List Undo/Redo — C Demo                        |\n");
    printf("+---------------------------------------------------------+\n");

    /* Create a manager with no size limit (0 = unlimited). */
    UndoRedoManager *mgr = manager_create(0);
    if (!mgr) {
        fprintf(stderr, "Failed to create manager\n");
        return 1;
    }

    /* --- Step 1: Insert "Hello" ---------------------------------------- */
    manager_execute(mgr, action_create(ACTION_INSERT, "Insert 'Hello'"));
    print_step("Step 1: Insert 'Hello'");
    manager_print(mgr);

    /* --- Step 2: Insert " World" --------------------------------------- */
    manager_execute(mgr, action_create(ACTION_INSERT, "Insert ' World'"));
    print_step("Step 2: Insert ' World'");
    manager_print(mgr);

    /* --- Step 3: Insert "!" -------------------------------------------- */
    manager_execute(mgr, action_create(ACTION_INSERT, "Insert '!'"));
    print_step("Step 3: Insert '!'");
    manager_print(mgr);

    /* --- Step 4: Undo (remove "!") ------------------------------------- */
    {
        Action *undone = manager_undo(mgr);
        print_step("Step 4: Undo");
        if (undone)
            printf("  Undone: %s \"%s\"\n",
                   action_type_name(undone->type), undone->data);
        manager_print(mgr);
    }

    /* --- Step 5: Undo (remove " World") -------------------------------- */
    {
        Action *undone = manager_undo(mgr);
        print_step("Step 5: Undo");
        if (undone)
            printf("  Undone: %s \"%s\"\n",
                   action_type_name(undone->type), undone->data);
        manager_print(mgr);
    }

    /* --- Step 6: Redo (re-insert " World") ----------------------------- */
    {
        Action *redone = manager_redo(mgr);
        print_step("Step 6: Redo");
        if (redone)
            printf("  Redone: %s \"%s\"\n",
                   action_type_name(redone->type), redone->data);
        manager_print(mgr);
    }

    /* --- Step 7: New action (truncates redo branch) -------------------- */
    manager_execute(mgr, action_create(ACTION_REPLACE, "Replace 'World'->'Universe'"));
    print_step("Step 7: Replace (redo branch truncated)");
    manager_print(mgr);

    /* --- Step 8: Undo all ---------------------------------------------- */
    print_step("Step 8: Undo all");
    while (manager_can_undo(mgr)) {
        Action *u = manager_undo(mgr);
        printf("  Undone: %s \"%s\"\n",
               action_type_name(u->type), u->data);
    }
    manager_print(mgr);

    /* --- Step 9: Redo all ---------------------------------------------- */
    print_step("Step 9: Redo all");
    while (manager_can_redo(mgr)) {
        Action *r = manager_redo(mgr);
        printf("  Redone: %s \"%s\"\n",
               action_type_name(r->type), r->data);
    }
    manager_print(mgr);

    /* --- Step 10: Clear ------------------------------------------------ */
    manager_clear(mgr);
    print_step("Step 10: Clear");
    manager_print(mgr);

    /* --- Step 11: Max-size demo ---------------------------------------- */
    manager_free(mgr);
    mgr = manager_create(3);  /* limit to 3 actions */
    print_step("Step 11: Max-size demo (limit=3)");
    for (int i = 1; i <= 5; i++) {
        char buf[64];
        snprintf(buf, sizeof(buf), "Action #%d", i);
        manager_execute(mgr, action_create(ACTION_INSERT, buf));
    }
    printf("  Inserted 5 actions with max_size=3:\n");
    manager_print(mgr);

    /* Cleanup */
    manager_free(mgr);

    printf("\n  Demo complete.\n");
    return 0;
}
