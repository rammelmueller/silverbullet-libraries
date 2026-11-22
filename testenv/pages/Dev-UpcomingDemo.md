# Upcoming Demo

Todoist-style daily list of the fixture tasks (`Dev/Fixtures/*` tagged `task`), with an Overdue section, per-day sections up to a 9-day horizon, per-day `+ Add task` buttons and completion checkboxes (turned on by the `Done` option; completing the weekly-repeat fixture rolls its due date forward).

${KanbanUpcoming(
  query[[from item = index.tag "page" where table.includes(item.tags, "task") and string.startsWith(item.ref, "Dev/Fixtures/")]],
  {
    {"Days", 9},
    {"Done", {"done"}},
    {"Tags", {"personal"}}
  }
)}

## Expected

- **Overdue**: `TaskOverdue` (red row, due 2026-11-05)
- **22 Nov · Today · Sunday**: `TaskToday`
- **25 Nov · Wednesday**: `TaskRepeat` with a ↻ weekly badge
- **30 Nov · Monday**: `TaskWaiting` (u8 more-solid tone does not apply here; rows are plain)
- `TaskOpen`/`TaskColdOpen` (no due) do not appear
- Reschedule button in the Overdue header moves all overdue rows to today; checkboxes complete rows (repeat rolls instead)
- Dates/fixtures are seeded around 2026-11-22 — refresh fixture due dates as days move on
