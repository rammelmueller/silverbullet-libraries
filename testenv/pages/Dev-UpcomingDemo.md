# Upcoming Demo

The board's status columns repeated per day as a compact grid: column panels run continuously through all lanes under one shared plain header row, the **Today** lane holds overdue cards in red tint + today's cards (`⇢ today` normalizes dates), and dashed lines separate the lanes. Empty days render too, with their ghost `+` card. Cards use the same look and drag & drop engine as the kanban board: **drag within a lane to change status, drag across lanes to change the due date**, drag into ✅ Done or click the green ✓ to complete it (recurring pages roll instead), 💤 snoozes, and the ghost `+` card in each lane's first column adds a task due that day.

${KanbanUpcoming(
  query[[from item = index.tag "page" where table.includes(item.tags, "task") and (string.startsWith(item.ref, "Dev/Fixtures/") or string.startsWith(item.ref, "tasks/"))]],
  {
    {"Days", 9},
    {"Columns", {
      {"open", "📥 To Do","purple"},
      {"waiting", "⏳ Waiting","orange"},
      {"in progress", "🏃 In Progress", "blue"},
      {"done", "✅ Done", "green"}
    }},
    {"Done", {"done"}},
    {"Tags", {"personal"}}
  }
)}

## Expected

- **Today · 22 Nov** lane: `TaskToday` (📥 To Do) and `TaskOverdue` (⏳ Waiting, red-tinted card, due 2026-11-05); `⇢ today` in the lane heading normalizes overdue dates
- **Tomorrow · 23 Nov** lane: empty, with ghost `+`; every day through 30 · Mon renders even when empty
- **25 · Wed** lane: `TaskRepeat` (weekly) — drag it across lanes (e.g. 30 · Mon) and its due follows the lane; drag it into ✅ Done and it rolls a week instead of settling (`2026-11-25` → `2026-11-29`, card returns to To Do); drop it back into Today and its due normalizes to 2026-11-22
- `TaskColdOpen` (no snoozeDate) does not appear; the status board hides future-snoozed pages, so `TaskRepeat` shows there only via the ⏰ toggle
- Dates/fixtures are seeded around 2026-11-22 — refresh fixture due dates as days move on
