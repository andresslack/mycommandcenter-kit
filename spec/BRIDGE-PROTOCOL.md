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
- Then, in order: the COACH aphorism set and its current position; Priority Rail open tasks (rank order, with due dates); done count (count only, not the log); panels in order, each with its items (title, detail, status, due date if any; a done item, one whose completed_at is set, is marked done) and links; a Project item (SPEC.md section 3.8) renders in full: its Type, Status, Target Completion, and Outcome / Goal when present, every open action in order with its due date, owner, blocker (or the explicit None state), and linked To-do state (the linked task id on the action row, and whether that To-do is done), plus a completed actions list; Parking Lot called out by name; and a read-only section listing the board's Category/SubCategory taxonomy table (SPEC.md section 2.8), so an external AI suggests categories that actually exist. The taxonomy section is read-only: no Bridge action edits the table.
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
panel and title are required. panel must match a panel title in the snapshot exactly. Optional: detail, notes, due_date, url, link2, link3, link4, link5, type, target_completion, status, outcome, and, on a Project item only, inline next actions action1 to action10 with actionN_due, actionN_owner, and actionN_blocker (see the Project authoring rules below).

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
Optional changes: title, detail, notes, status, due_date, url, link2, link3, link4, link5, type, target_completion, outcome. The value none clears a field. Numbered action keys (action1 and its kin) are not accepted here; they are rejected with a pointer to Formats 9 to 11 below.

Format 9, add one next action to a Project item:
```
action: add-item-action
panel: Projects
item: Fence repair quotes
action: Get the third quote
due: 2026-11-12
owner: Alex
blocker: Waiting on the contractor list
```
The first action: line names the verb, as in every format. Because that line is taken, the action's own text rides on a second action: line, exactly as shown. panel, item, and the second action: line (the new action's text) are required. Optional: due, owner, blocker. The action is appended to the item's action list. Rejected on a Generic item, and rejected when the item already has 10 actions.

Format 10, update one next action:
```
action: update-item-action
panel: Projects
item: Fence repair quotes
action: Get the third quote
due: 2026-11-14
```
The second action: line carries the action's exact current text, matched ignoring case; zero matches or more than one match fails the request and nothing changes. Optional changes: text (renames the action), due, owner, blocker. The value none clears due, owner, or blocker. Omitted fields are preserved, and an action's explicit blocker None state is preserved unless its blocker is set or cleared in the request.

Format 11, complete one next action:
```
action: complete-item-action
panel: Projects
item: Fence repair quotes
action: Get the third quote
```
Completion follows the board editor's Done path for a next action exactly (SPEC.md section 3.8). An action already linked to a To-do completes that To-do. An action with no linked To-do has its To-do created and completed in the same step, so it lands in the Done log and never sits on the open rail. This is the only Bridge path that creates a linked To-do, and only on an explicit complete request; the add and update verbs never create To-dos. Completing an already completed action is rejected. There is no delete-item-action through the Bridge.

Project authoring rules (Formats 3, 8, 9, 10, 11):
- type is generic or project. target_completion is a YYYY-MM-DD date and is accepted on Project items only. status is validated against the board's status values (open, routine, active, blocked) and stored lowercase; it is accepted on add as well as on update. The legacy status value build is also accepted, for requests written against an older board, and it lands as Active: it is stored and rendered as active, never as a separate Build status. Quick Open entries keep their stored link status with no dot shown; link is not a status a Bridge request sets.
- outcome is a Project item's Outcome / Goal text. It is stored in the item's existing detail field (limit 600), so detail already writes this field; outcome is an explicit Project-only alias for it. Supplying both keys with different values is rejected, and outcome is rejected on a Generic item.
- Links: url stays the first link, exactly as before. link2 to link5 append to the item's links list in order, contiguous with no gaps (link2 requires url; each value at most 2048 characters). When any linkN key is present, the whole list is written through the board's links carriage on addpanelitem and updatepanelitem (SPEC.md section 6 and section 7 surface 1): link 1 is labeled with the item title, the rest "Link 2" to "Link 5". Note for builders: the kit board publishes no separate set-links action; the links list rides the existing add and update panel item actions, and a Bridge implementation must use that carriage rather than look for a dedicated links action. On update, the numbered links merge onto the stored list; a link can be cleared only from the last one down.
- Inline next actions ride add-panel-item only, and only on a Project item: action1 to action10 (text at most 300 characters), with actionN_due (YYYY-MM-DD), actionN_owner (at most 120 characters), and actionN_blocker (at most 300 characters). Numbering must be contiguous from 1; an actionN_ key without its actionN is rejected. An omitted blocker means unset; the Bridge never sets the board's explicit blocker None state on an action it creates.
- A next action's To-do link lives on the action row as the linked task id; the kit dedupes by that row link. The kit has no blocked_by field on tasks, and nothing in these formats touches one.
- Field limits follow the kit's own records where they already differ from any other board's limits.

Project fields and next actions (SPEC.md section 3.8) are authored through the Bridge by Formats 3, 8, 9, 10, and 11 above; the Bridge is no longer preservation-only for Project items. Workstream link fields are board-only. A To-do's optional Workstream panel link and optional item link inside that panel (SPEC.md) have no Bridge keys in any format above: no request format carries them, a request that tries to set them has no key to set them with, and applying any Bridge update leaves stored Workstream links exactly as they are, untouched. Linking a To-do to a Workstream is done on the board itself. Preservation still governs everything a request does not carry: applying an add-panel-item or update-panel-item request leaves every field the request omits exactly as stored, including an item's type, its Project fields, its next actions, and its completed_at, and an update that omits a field never clears it. The no-status-dot flag (SPEC.md section 3.6) is preservation-only in the same way: no request format carries it, and applying a request never sets or clears it. A url in an add-panel-item or update-panel-item request is written as the item's first Links entry and into its legacy url field, so the card and the editor agree (SPEC.md section 7 surface 1); an update that omits url leaves the item's links untouched.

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
- Workstream link fields are board-only and have no Bridge keys. Do not invent keys for them; a Bridge update never sets, clears, or moves a stored Workstream link.
- The legacy status value build is accepted and lands as Active.
- Deleting through the Bridge still honors the board's rule: the external AI must have the user's confirmation in its own conversation before submitting a delete request.

## 5. If the user has no Google Drive

In order of preference: (1) the user creates or uses a free Google account only for the Bridge folder and connects it in both their Muse and their external AI chats; (2) the Bridge is skipped and the board works normally without it; (3) no other transport is supported in this version. Do not improvise a transport (email, shared documents from another provider) in this version.
