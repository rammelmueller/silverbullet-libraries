# Reminder Demo

Fixture-backed demo for the Reminder library. Fixture pages live under `Dev/Fixtures/` tagged `reminder` with `reminderDate`/`reminderTime` frontmatter.

## Active reminders (due)
${get_active_reminders()}

## Reminder wall
${ReminderWall(nil, {"MaxPerLine", 3})}

## Expected

- Fixtures set one reminder due (yesterday 09:00) and one future date; the list should show only the due one, the wall shows the due note (yellow) and hides the snoozed one until ⏰ is toggled
