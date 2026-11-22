# Kanban Demo

This fixture proves the Kanban board cross-page workflow: three task pages under `Dev/Fixtures/` (tagged `task` + `personal` in frontmatter) should render as cards in their `status` columns with tag chips in the top bar.

${KanbanBoard(
  query[[from item = index.tag "page" where table.includes(item.tags, "task") and string.startsWith(item.ref, "Dev/Fixtures/")]],
  {
    {"Column", "status"},
    {"Columns", {
      {"open", "📥 To Do","purple"},
      {"waiting", "⏳ Waiting","orange"},
      {"in progress", "🏃 In Progress", "blue"}
    }},
    {"Tags", {"personal"}},
    {"Fields", {"due", "priority"}}
  }
)}

## Expected

- **To Do**: `task-open` + `task-cold-open`
- **Waiting**: `task-waiting`
- **In Progress**: *(empty column with + prompt)*
- Top bar chips for distinctive tags (e.g. `#work`), snooze state resets on refresh
