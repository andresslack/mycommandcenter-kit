# AI Bridge Protocol

Version: current kit version (see the VERSION file at the kit root)
Module: AI Bridge. Purpose: let AI chats outside the user's Muse (for example Claude, ChatGPT, Gemini, or Grok) see the user's MyCommandCenter board and request changes to it, without any of them having direct access to the board.

## 1. How it works

The board is a private app inside the user's Muse. External AI chats cannot open it. A folder in the user's own Google Drive, named MyCommandCenter Bridge, is the shared mailbox:

- The user's Muse keeps a read-only snapshot of the board in the folder, refreshed every hour.
- An external AI reads the snapshot through its own Drive connection.
- To change something, the external AI creates one small request file in the folder.
- The user's Muse checks the folder every 15 minutes, applies valid requests to the real board, and renames each request file to show the outcome.

This protocol is AI-agnostic on purpose: any assistant that can read Drive files and create new Drive files can use it. Creating files is the requirement; most Drive connections cannot edit existing files, and the protocol never asks for an edit.

## 2. Jobs on the user's Muse side

- Snapshot job, hourly: call getdashboard, render the snapshot file (section 3a) to the Bridge folder, updating the same file in place (same name, same file if the Drive tools allow it). 
- Inbox job, every 15 minutes: list the folder; process every file whose name starts with NCC-Request- and has not been processed (no APPLIED- or ERROR- prefix); for each, parse and apply per section 4, then rename per section 4.4. If there are no new requests, do nothing and report nothing.

## 3. Folder contents

a) MyCommandCenter.md, the snapshot. Never edited by an external AI. Format:
- First line: # MyCommandCenter Snapshot
- Second line: Generated YYYY-MM-DD HH:MM (user's timezone)
- Then, in order: the COACH aphorism set and its current position; Priority Rail open tasks (rank order, with due dates); done count (count only, not the log); panels in order, each with its items (title, detail, status, due date if any; a done item, one whose completed_at is set, is marked done) and links; a Project item (SPEC.md section 3.8) also renders its Next and Stuck lines, taken from its first open action; Parking Lot called out by name; and a read-only section listing the board's Category/SubCategory taxonomy table (SPEC.md section 2.8), so an external AI suggests categories that actually exist. The taxonomy section is read-only: no Bridge action edits the table.
- Keep it compact. It is a working view, not an archive.

b) BRIDGE-README.md, the protocol file for external AIs. Its content is section 4 of this spec, rewritten in second person for the external AI, plus the rules in section 4.5. The setup prompt generates it from this spec; do not ship a separate copy in the kit.

c) Request files, created by external AIs, named NCC-Request-<short-topic>.md, one request per file.

## 4. Request format (this is what BRIDGE-README.md teaches)

File body: simple key: value lines, one per line. Lines starting with # are ignored. Exactly one action per file.

Format 1, new task:
```
action: add-task
title: Call the dentist
due: 2026-11-04
detail: Ask about the crown appointment
estimate: 30m
```
title is required. due must be YYYY-MM-DD and a real date. estimate must be one of 5m, 15m, 30m, 1h, 2h, 4hr, 6hr, 8hr, 10hr, 12hr, 12+hr. Optional: notes, waiting_on, project_area. Field limits follow the board's task record (SPEC.md section 2.1): title 240 characters, detail 600, notes 5,000, waiting_on 5,000, project_area 240.

Format 2, new panel:
```
action: add-panel
title: Garden Project
```

Format 3, new panel item:
```
action: add-panel-item
panel: Projects
title: Fence repair quotes
detail: Three quotes, decide by Friday
due_date: 2026-11-07
```
panel and title are required. panel must match a panel title in the snapshot exactly. Optional: detail, notes, due_date, url.

Format 4, complete a task:
```
action: complete-task
task: Call the dentist
```

Format 5, delete a task:
```
action: delete-task
task: Call the dentist
```

Format 6, update a task:
```
action: update-task
task: Call the dentist
due: 2026-11-05
```
task (the exact current title) is required. Optional changes: title, due, detail, notes, estimate, waiting_on, project_area, rank. Only listed fields change. The value none clears a field. estimate, when given, must be one of the values Format 1 lists.

Format 7, delete a panel item:
```
action: delete-panel-item
panel: Projects
item: Fence repair quotes
```

Format 8, update a panel item:
```
action: update-panel-item
panel: Projects
item: Fence repair quotes
status: blocked
due_date: 2026-11-09
```
Optional changes: title, detail, notes, status, due_date, url. The value none clears a field.

Project fields and next actions (SPEC.md section 3.8) cannot be created or changed through the Bridge: no request format carries them. Applying an add-panel-item or update-panel-item request leaves an item's type, its Project fields, its next actions, and its completed_at exactly as stored: the Bridge is preservation-only for all of them, and an update that omits a field never clears it. The no-status-dot flag (SPEC.md section 3.6) is preservation-only in the same way: no request format carries it, and applying a request never sets or clears it. A url in an add-panel-item or update-panel-item request is written as the item's first Links entry and into its legacy url field, so the card and the editor agree (SPEC.md section 7 surface 1); an update that omits url leaves the item's links untouched.

### 4.4 Outcomes and renaming
- Success: rename the file to APPLIED-<original name>. The board change is real before the rename.
- Failure: rename to ERROR-<original name> and prepend a note at the top of the file saying what was wrong. Nothing on the board changes.
- A request is applied at most once. APPLIED- and ERROR- files are never reprocessed.

### 4.5 Rules the protocol teaches external AIs
- Lookups (complete, update, delete) match titles exactly, ignoring case. If nothing matches, or more than one thing matches, the request fails with an error and nothing changes. Deletes are permanent. delete-task matches open tasks only: a completed task cannot be deleted through the Bridge (deleting one is done on the board itself, in the Done log).
- Check the snapshot before adding anything; if it is already there, do not submit a duplicate. The snapshot can lag the board by up to an hour.
- Never invent deadlines, estimates, or links. Only use dates and facts the user gave, or that appear in the snapshot.
- Keep detail to one or two sentences.
- If unsure which format fits, ask the user instead of guessing.
- Deleting through the Bridge still honours the board's rule: the external AI must have the user's confirmation in its own conversation before submitting a delete request.

## 5. If the user has no Google Drive

In order of preference: (1) the user creates or uses a free Google account only for the Bridge folder and connects it in both their Muse and their external AI chats; (2) the Bridge is skipped and the board works normally without it; (3) no other transport is supported in this version. Do not improvise a transport (email, shared documents from another provider) in this version.
