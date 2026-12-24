Build a personal planning calendar for a remote software engineer using the provided
calendar.json seed data (people, projects, events, and tasks related by stable IDs).

- Responsive monthly and agenda views with previous/next/today navigation.
- Seed dates relative to the user's local today once, then persist.
- Show project and people names on corresponding events and tasks on their due dates.
- Create, edit, delete and filter entries; toggle task completion.
- Detect overlapping timed events on the same day and warn before saving; all-day
  events do not count as timed conflicts.
- Search event/task titles and filter by project.
- Validate required fields, dates, and start/end ordering.
- Store state in localStorage; include explicit reset with confirmation.
- Use an accessible, understated white/off-white interface with forest-green accent.
  Make the date grid readable, with a mobile agenda view.
- Support keyboard navigation and labeled forms. Use data relationships instead of
  duplicating display values. Use the provided synthetic data only.

Use complete plain HTML, CSS, and JS modules. Prioritize working CRUD, time
navigation, filtering and persistence over decorative features.
