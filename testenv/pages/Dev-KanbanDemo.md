# Kanban Demo

This fixture proves the Kanban board cross-page workflow: task pages under `Dev/Fixtures/` (tagged `task` + `personal` in frontmatter) render as cards in their `status` columns with tag chips in the top bar, sorted by urgency (descending; ties break to the oldest first via `SortSecondary`).

Cards are graded by urgency within colored columns: urgency 5 = today's familiar look, higher urgency fades toward solid color (tops out at 20) — compare TaskWaiting (u8) vs TaskToday (u4) vs the fully solid peak.

${KanbanBoard(
  query[[from item = index.tag "page" where table.includes(item.tags, "task") and (string.startsWith(item.ref, "Dev/Fixtures/") or string.startsWith(item.ref, "tasks/"))]],
  {
    {"Column", "status"},
    {"Columns", {
      {"open", "📥 To Do","purple"},
      {"waiting", "⏳ Waiting","orange"},
      {"in progress", "🏃 In Progress", "blue"},
      {"done", "✅ Done", "green"}
    }},
    {"Tags", {"personal"}},
    {"Fields", {"due", "priority"}},
    {"SortSecondary", "creationDate"},
    {"Done", {"done"}}
  }
)}

## Expected

- **To Do**: `TaskOpen` + `TaskColdOpen` + `TaskToday` + `TaskRepeat` sorted by urgency desc, ties oldest-first
- **Waiting**: `TaskWaiting` (u8) and `TaskOverdue` (u8) — visibly more solid than u5 cards
- **Done**: empty with + prompt; dropping `TaskRepeat` (weekly) here rolls it forward: status → open, due → next occurrence strictly after today, brief glow on the destination card; a non-recurring card just moves there
- The green ✓ on any card completes it without the Done column (same roll/landing behavior); the 🗑 button rests slightly red
- Ghost `+` tasks land under `tasks/` (the template's `suggestedName`) and appear in this board after the widget refresh
- Chip/snooze state is per-board now: toggle a chip here and note other boards stay unaffected
