# Kanban Doctor

Diagnostic page for the Kanban board family (works in any space — it uses only `${query…}` widgets, no Lua). Read it top to bottom when a board renders but finds nothing.

## 1. Which tags exist in the index

These are the tag names the index currently knows (from any frontmatter, any body `#hashtag`, any tagged page):

${query[[from t = index.tags() where not t.name == "page" select {tag = t.name}]]}

Your board queries look for a tag in this list. Is the one you expect there?

## 2. Pages carrying the tag you are looking for

Replace `task` below with the tag you expect (as often as it appears):

${query[[from p = index.tag "task" select {name = p.name, status = p.status, due = p.due, tags = p.tags} limit 20]]}

- If a page is missing here → it does not carry this tag as a **page tag** — see troubleshooting below.
- If it appears here but not on the board → the board's query/`Tags` option doesn't match (spelling, extra tag, folder filter).

## 3. What the board query sees in your recent pages

The 10 most recently edited pages, exactly as the board sees them (`tags` is what a board query can match on):

${query[[from p = index.tag "page" order by p.lastModified desc limit 10 select {name = p.name, tags = p.tags, lastModified = p.lastModified}]]}

## Troubleshooting checklist

- **Body hashtags don't count**: `#task` written inside the page text is indexed as a hashtag, but `page.tags` — what board queries read — only contains **frontmatter** tags. Add a frontmatter block: `tags:\n- task`.
- **Tasks must be pages**: the board lists *pages*, not inline checkbox items from the task plugin.
- **Spelling/case**: the tag must match exactly between your page's frontmatter and the board's query/`Tags` option.
- **Stale index**: after big changes, run a full client reboot (SilverBullet side menu → reload, or restart), or `system.reboot()` from anywhere.
- **Board config**: `Tags` requires *all* listed tags; a `status` column list hides pages whose status matches no configured column.

## Deeper checks (CLI)

With the SilverBullet CLI (`sb`) connected to your space:

```bash
sb lua 'query[[from t = index.tags() select t.name]]'     # tags in the index
sb lua 'query[[from p = index.tag "task" select p.name]]' # pages with your tag
sb lua 'query[[from p = index.tag "page" limit 5 select {name = p.name, tags = p.tags}]]'
sb lua 'system.reboot()'                                  # force re-index + script reload
sb logs -n 30                                             # client errors
```
