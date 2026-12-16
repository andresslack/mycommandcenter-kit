# Routine Catalog and Entry Types

Version: current kit version (see the VERSION file at the kit root)
The recurring panel runs on a typed entry system. This file defines the seven entry types, their behavior, and the standard catalog. seed/SEED.json is the machine-readable seed; if the two ever disagree, SEED.json wins for what gets built, and this file explains the behavior.

## 1. The type system

- The recurring panel's "+" opens a type picker (other panels keep the simple title-only add). Seven types:
  1. Daily check: due every day; checked with a date.
  2. Weekday-only check: due Monday to Friday only; checked with a date.
  3. Multiple times a day: the sessions model (section 2).
  4. Brief / report: carries long notes text and opens in the reader view. Not a checkoff entry. The Email Brief entry is not this type: it carries the dedicated Email briefs type, created only by the Email Brief setup (EMAIL-BRIEF.md section 2b).
  5. Weekly check: the user picks the due weekday; checked per week (weeks run Monday to Sunday, the same rule the cue pills use).
  6. Monthly check: due day 1 to 29 picked by the user, or "Last day of Month", stored distinctly as the value "last" and resolved to each month's real final day. Legacy stored values 30 and 31 are read as "last".
  7. Every N days: an interval in days; due when N days have passed since the last check (or since creation, if never checked).
- Behavior keys off the stored type and its config, never the entry's title. Renaming an entry never strips its behavior, its checkoffs, or its cue pills. Never implement behavior by matching titles.
- Entries reorder only while the panel's sort is My order (section 8): press-drag from any open area of a card, no grip. In every other sort mode the cards are not draggable.
- The entry editor has no Status and no Due fields (standard-panel editors keep both). Routine entries render no status dot anywhere; an entry can still carry a stored status, and stored values are never stripped. In the entry editor, the "Routine Ops type" block sits directly above NOTES (order: TITLE, DETAIL, Routine Ops type, NOTES, Links, Delete/Cancel/Save).
- Per-entry links: an entry supports a list of links (label plus destination, up to 20), editable in the entry's Edit window and rendered clickable on the entry, under SPEC.md section 7 surface 3. A pre-existing single link on an entry migrates in as the first list item.
- The weekly audit at the top of the panel is panel-level furniture, not an entry. It sits pinned at the top in the Default sort; in A-Z it sorts by its title among the other entries; in My order it holds a stored slot in the manual order (at the top by default), stored per panel as the weekly audit position (SPEC.md section 6), and can be dragged like an entry in that mode only. Its weekly cycle never resets its slot.

## 2. Sessions (Multiple times a day)

- Each session has a stable key, a label, and a time. Per-session completions are stored against the session key, not the label.
- Relabeling or retiming a session never erases that day's check for it. Removing a session removes its future checkoffs; its past record is simply no longer shown. Adding a session adds an unchecked session for today.
- At least one session is required. Sessions display sorted by time. Sessions are fully editable: add, remove, relabel, retime.
- Board session times are board-only state. If the setup created external reminder jobs for a reviews entry, changing the board's session times does not retime those jobs. Muse must either update both when the user changes times, or tell the user plainly that they are separate and offer to update the reminders too.

## 3. Due-soon cue pills (weekly and monthly entries only)

Filled badges. Warning tier: solid gold #d4a72c with near-black text. Urgent tier: deepened red #b23a26 with white text. (A lighter red does not reach readable contrast with white text; both of these tiers meet WCAG AA against the panel fill.) The same colors are used for the to-do priority-tag pills (SPEC.md section 2.5).

Weekly entries:
- Gold "Due tomorrow" on the day before the due weekday.
- Red "Due today" on the due weekday.
- Red "Past due · due <Ddd Mon D>" from the day after the due weekday until the entry is checked for that week or the week rolls over.
- Nothing is shown when the entry is checked for the current week, when no weekday is set, or when the due day is more than a day away.

Monthly entries:
- Gold "Due in N days" when the due day is within 3 days.
- Red "Due today" on the due day.
- Red "Overdue · due <Mon D>" once past due, persisting until the entry is checked or the month turns.
- The due day resolves through the "Last day of Month" value, so a "last" entry is due on the 28th, 29th, 30th, or 31st as the month dictates.

Daily, weekday, sessions, brief, and interval entries show no cue pills in this version.

## 4. Catalog: seeded at core install (all packs)

Seeded with their types (types in brackets):
- Daily board review [Daily check]. Detail: Open the board, look at the To-do's list, pick the day's top items.
- Empty the Parking Lot [Weekly check; weekday picked in the interview, or left unset until the user picks one]. Detail: Move every Parking Lot item to a permanent panel, convert it to a to-do, or delete it. This entry protects the Parking Lot from becoming storage (OPERATING-RULES.md, routine behaviors).
- Weekly audit [Weekly check; same weekday note]. Detail: Wins, stalls, next week focus. Done with Muse, the result is saved to the board's weekly audit via saveweeklyaudit.

## 5. Pack additions

Small Business Operator adds:
- Weekly money check [Weekly check]. Cash position, bills due this week, invoices waiting.
- Customer follow-up review [Weekly check]. Which customers are waiting on something from us.

Consultant / Client Work adds:
- Client follow-up review [Weekly check]. Which clients are waiting on something from me.

## 6. Created by module setups (not seeded)

- Email Brief [Email briefs]. Created by prompts/03-email-brief-setup.md with the dedicated "Email briefs" type (EMAIL-BRIEF.md section 2b); the generic Brief / report type described above is a different, ordinary type. It carries up to six brief times a day: a blank slot shows no chip, checkbox, or "Brief n" entry, and if all six are blank the entry shows exactly three starter chips, Brief 1 to Brief 3. Its notes carry the rolling combined stack, assembled server-side from the 3 most recent days that have brief files (EMAIL-BRIEF.md section 7). Never create a second Email Brief entry.
- Daily reviews entry [Multiple times a day]. Created by prompts/05-reviews-and-file-log-setup.md part A. Title from the user's habit (for example "LinkedIn Daily Reviews"). Sessions are the times the user named. If the user has more than one review habit, create one entry per habit, each with its own sessions; never merge two habits into one entry.

## 7. Rules for all recurring entries

- A recurring entry is a checklist entry, not a to-do: it never goes on the To-do's rail, and checking it never creates a to-do.
- Entries can be added, renamed, re-typed or re-configured (cycle, weekday, due day, interval, sessions), or removed by the user at any time, except the Email Brief entry, whose notes format is load-bearing: renaming it is fine, deleting it pauses the board copy of the brief (the setup prompt can recreate it, and Muse should say that if the user deletes it).
- Muse never checks an entry or a session off on the user's behalf (OPERATING-RULES.md rule 2).
- Migration: converting an existing untyped entry to this system must be lossless. Checkoffs recorded under the older model (for example a reviews entry's same-day session checks) carry into the typed model intact, against the session keys created for them. The upgrade prompt promises this; keep the promise testable.

## 8. Panel presentation and sorting

- Header: the recurring panel's header is a single row in both header-toggle states (it is the exception to SPEC.md section 3.6's two-row headers): title and its edit pencil at the left; at the right, the sort dropdown, the item count, the "+" add control, and the collapse toggle. The sort dropdown is a ghost control like Quick Open's: no fill, a dim label plus chevron, and a faint border on hover or focus, at 74px wide by 22px tall, in the Light and Dark pair SPEC.md defines.
- Quiet hierarchy: entry titles render at 13px, weight 800; detail lines are dimmed a step. Card links are quiet: no gold, no resting underline (underline on hover and keyboard focus), dimmed chain icon and external marker, with a Copy control on each link row. A checked session chip recedes (gray check, subdued label); unchecked chips are full strength (SPEC.md section 4 carries the shared chip rule).
- Fills and borders: the panel keeps its steel-blue identity in both themes, using the Light and Dark fill and card pair SPEC.md defines for this panel, never a dark-only fill. The Friday weekly audit card keeps its own green-tinted fill in both themes. Every entry card carries a 1px solid border in the theme-paired border tone with 6px rounded corners and 6px of added right padding inside the card (Details links and completion controls end 7px in from the card's right edge), and consecutive entries sit 7px apart vertically. The weekly audit card's green state border stays intact at the same 6px radius.
- Card links collapse: an entry's card-face links are collapsed by default behind a toggle in the links renderer: a chain icon, "Links (n)", and a chevron (right when collapsed, down when expanded), subdued, shown only when the entry has links. Expanded shows the link rows as before. The state is session-only; every fresh load starts collapsed.
- Sorting: the panel's sort dropdown offers exactly Default, A-Z, and My order. Default is the panel's fallback and initial state: when the stored sort is unset or holds a value outside these options, the panel renders in Default and the dropdown shows "Default". Default order: the weekly audit pinned first; then entries grouped by cadence from each entry's stored type: multiple times a day first (the Email Brief entry included), then daily check and weekday-only check, then weekly check, then monthly check, then every N days, then anything else; alphabetical by title within each group. The order is computed from types and titles only, so an entry moves only when its type changes or an entry joins or leaves its group. A-Z is alphabetical by title, with the weekly audit card sorted by its title among the other entries. My order is the stored manual order (below).
- My order: entries render in the stored manual order, which the weekly audit also occupies at its own stored slot. The first time My order is chosen, the manual order's baseline is the order the entries are displayed in at that moment; a newly added entry joins at the end. A per-panel baseline flag (SPEC.md section 6) records that the baseline has been established: the reorder action sets it on any committed reorder, so a later first pick of My order never re-baselines over the user's own order. Reordering is by press-drag (SPEC.md section 4): press on any open area of a card (never on an interactive control), drag with the shared insertion line showing the landing spot, and drop; the new order is written to the stored order and persists across reloads and sort changes. The sort dropdown carries the tooltip "My order: drag entries to arrange them yourself.", and while My order is active a subdued explainer line at the top of the panel body reads: "My order. Press on an open area of an entry and drag it to where you want it. The order is saved as you drop." It shows only in My order.
- Weekly audit text: the audit card's title carries the same rule as the other entry titles (13px, weight 800). Its state chip carries the Email Brief View button's exact look (EMAIL-BRIEF.md section 2b: subdued steel blue #527a99 at rest with no fill, filled #2f6fa3 with #eaf3fb text on hover and focus). The expand triangle after the state label renders only for the Complete and saved Draft states, so Start reads bare "Start" and the chip shrinks to its text. The card's smallest text tier (the "Week ending..." subtitle, the form labels including the numbered priority circles, the "NEXT WEEK'S TOP THREE" heading, the footer status line and its error variant, and the Save draft and Complete review button text) renders at 9.6667px; the state chip and the circled letter badge render at 10px, the field text and placeholders at 11px, and the title at 13px.
