# Upcoming Demo

The board's status columns repeated per day, stacked vertically: an **Overdue** lane collecting everything overdue (red cards, `⇢ today` button, not a drop target — drag cards out to reschedule), then one lane per day through a 9-day horizon (full headings for Today/Tomorrow, slim ones after). Cards use the same look and drag & drop engine as the kanban board: **drag within a lane to change status, drag across lanes to change the due date**, 💤 snoozes, the ghost `+` card in each lane's first column adds a task due that day, and the circle checkbox completes (recurring pages roll instead).

${KanbanUpcoming(
  query[[from item = index.tag "page" where table.includes(item.tags, "task") and string.startsWith(item.ref, "Dev/Fixtures/")]],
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

- **Overdue** lane: `TaskOverdue` (red card) sitting in the ⏳ Waiting column, `⇢ today` in the lane heading
- **Today · 22 Nov** lane: `TaskToday` in 📥 To Do; **Tomorrow · 23 Nov** full heading
- **25 · Wed** lane: `TaskRepeat` (weekly) — click its circle: due rolls a week and the card moves to that day's lane; drag it into ✅ Done and it rolls instead of settling; drag it across lanes (e.g. 30 · Mon) and its due follows the lane
- `TaskOpen`/`TaskColdOpen` (no due) do not appear
- Dates/fixtures are seeded around 2026-11-22 — refresh fixture due dates as days move on
