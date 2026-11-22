# Upcoming Demo

Board-style day view over the fixture tasks (`Dev/Fixtures/*` tagged `task`): an **Overdue** column collecting everything overdue (red cards, `⇢ today` button in the heading), then one column per day through a 9-day horizon — full heading for Today/Tomorrow, slim ones after. Cards use the same look and engine as the kanban board: **drag a card between day columns to move its due date**, 💤 snoozes, the ghost `+` card adds a task due that day, and the circle checkbox completes (recurring pages roll instead).

${KanbanUpcoming(
  query[[from item = index.tag "page" where table.includes(item.tags, "task") and string.startsWith(item.ref, "Dev/Fixtures/")]],
  {
    {"Days", 9},
    {"Done", {"done"}},
    {"Tags", {"personal"}}
  }
)}

## Expected

- **Overdue**: `TaskOverdue` (red card, due 2026-11-05) with `⇢ today` in the heading; the column itself is not a drop target
- **Today · 22 Nov**: `TaskToday`; **Tomorrow · 23 Nov** full heading; later days slim (`25 · Wed` etc.)
- **25 · Wed**: `TaskRepeat` (urgency 5) — click its circle: due rolls a week (2026-11-25 → 2026-11-29) and it re-sorts into that day's column; drag works too: drop it on `30 · Mon` and its due becomes 2026-11-30
- `TaskOpen`/`TaskColdOpen` (no due) do not appear
- Dates/fixtures are seeded around 2026-11-22 — refresh fixture due dates as days move on
