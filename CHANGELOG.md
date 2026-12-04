# Changelog

## 0.18.0 - 2026-12-04

- The Herdr app's mod works on Windows (#5, reported by @azinsharaf).
  `herdr-omnisearch app-search` could not start there, because it needed
  `fcntl`, `curses` and Unix sockets, which Windows does not have. Lock files
  now use `msvcrt` on Windows, the terminal picker loads `curses` only when it
  is there, and a Herdr TUI socket counts as not running where Unix sockets
  are missing. Session search works there too. The Herdr TUI plugin and its
  terminal picker still need Linux or macOS.
- What `hc`, `herdr`, `ssh` and `fzf` print is read as UTF-8 whatever the
  locale says. On Windows, and on Linux or macOS with a locale that is not
  UTF-8, a curly quote on a terminal's screen left the search empty or showed
  as garbage. `config.ini` is read as UTF-8 too, with or without the byte
  order mark Windows editors add.
- The README says that a terminal with no agent, such as a plain shell, is not
  listed, and that `unknown_without_agent = false` under `[skip]` lists it.

## 0.17.5 - 2026-11-21

- Fix OmniSearch crashing on open. Each open asked every machine for its
  agent launchers, and that call never gives up when a machine's connection
  went stale after the Mac slept. The waits piled up until the app refused
  OmniSearch anything new, and the popup crashed until the app restarted.
  Each machine is now asked once, and every popup shares that answer.
- Rows are named workspace › tab, as the app's tab bar names them: the tab's
  name when you named it, else the agent's title, else "Tab 2". A row never
  shows its workspace alone.
- Searching a tab's or workspace's name finds the agent in it, even though
  `herdr-omnisearch` never sees tab names.
- Copy the mod's `main.js` into the app again.

## 0.17.4 - 2026-11-17

- Search words match whole words. "ai" used to match inside "said", "main" and
  "training", so unrelated agents ranked as name matches and every snippet lit
  up in the middle of words. A word now counts only where a word starts, so
  "ai" finds `AI`, `AI_Config` and "Ryzen AI". Rows that match only inside
  other words come last, with nothing highlighted.
- When results come from more than one machine, a Best match section comes
  first with the agents named like your search, the exact name first. Typing a
  workspace's name and pressing Enter goes there, whichever machine it is on.
- "Said earlier in this session" is no longer highlighted as if it matched.
- Copy the mod's `main.js` into the app again.

## 0.17.3 - 2026-11-17

- Recent follows the app. It used OmniSearch's own status, where an agent
  that finished stays "done" until it runs again, and the session catalog's
  times, which lag by hours. So the same agents that finished days ago stayed
  on top. Recent, the status marks and the order of the list now use the
  app's live view of each agent: "done" turns "idle" once you have looked at
  it, and agents are ordered by when they last changed. Recent rows no longer
  show the catalog's age.
- Copy the mod's `main.js` into the app again.

## 0.17.2 - 2026-11-16

- Every result says why it is listed. While you search, the Herdr app's
  OmniSearch lists rows by why they matched: their workspace or session name
  first, then what they show or said, then a file path they mention, then
  something said earlier in their session, and last the ones that only run in
  a folder with that name. Each row's second line shows that reason: the
  matching text, `in …/folder`, or "Said earlier in this session", and the
  preview shows the folder instead of unrelated screen text.
- Query words are highlighted in workspace and session names too.
- Rows are named workspace › session, since workspace names often hold a `/`
  of their own. Long workspace names are cut without leaving a gap, and Codex
  titles that end in a shortened folder name lose that tail.
- Copy the mod's `main.js` into the app again.

## 0.17.1 - 2026-11-16

- The Herdr app's OmniSearch fits its window at any zoom. With the app zoomed
  in or out, the popup came out too tall and its footer was cut off. It also
  stopped at 800px tall instead of filling its share of a larger window, and
  cut its footer off in a window shorter than that.
- Copy the mod's `main.js` into the app again.

## 0.17.0 - 2026-11-16

- Jump back to who needs you. With nothing typed, the Herdr app's OmniSearch
  opens on a Recent section: up to four agents, the ones waiting on you first,
  then the ones that spoke last. The terminal you are in is never one of them.
  Live rows from `app-search` now carry `active`, when their session last
  changed.
- Rows are named workspace / session, like `web / fix login`, without the
  workspace or folder said twice.
- Move a TUI agent into the app. Shift+Enter on an idle or done agent in a
  herdr TUI pane closes the pane and resumes its session in the app, in a space
  named like its TUI workspace. A blocked or working agent stays where it is,
  and a toast says why.
- Scrolling works. The list no longer jumps back to the selection while answers
  come in, trackpad scrolling moves by the distance you scroll instead of 36
  times that, and the conversation preview scrolls back through older messages.
- The footer counts each agent once instead of counting Recent rows twice.
- The mod now has a preview picture and is listed in the herdr.dev gallery.
- Upgrade the command on every machine (`uv tool install --force`) and copy the
  mod's `main.js` into the app again.

## 0.16.1 - 2026-11-14

- Keep the TUI plugin's environment out of herdr-core. When no herdr-core ran,
  the plugin's watcher started one through `hc`, and that core kept the
  plugin's `PYTHONPATH` and one pane's `HERDR_PANE_ID` for every terminal after
  it: an upgraded `herdr-omnisearch` still ran the plugin's older code there,
  and Claude Code in an app terminal could report to that TUI pane. `hc` now
  runs without `PYTHONPATH` or any `HERDR_*` variable. A core started this way
  before keeps its environment until it restarts (`hc server restart`).

## 0.16.0 - 2026-11-14

- See why a result matched. The Herdr app's OmniSearch now opens as a large
  window with the results on the left and a preview on the right. While you
  search, the preview shows the whole text a row matched, with your words
  highlighted.
- Read an agent's conversation, not its screen. For an agent whose session is
  known, the preview shows its newest messages: yours on a tinted block, the
  agent's rendered as Markdown. It reads the end of the session's history file
  each time, so a live agent's newest message is there at once, at full width
  however narrow its pane is. The new `app-conversation` command answers these
  previews; live rows from `app-search` now carry `session_id`.
- Otherwise the preview shows the agent's screen: a herdr TUI pane in its own
  colors, an app terminal as plain text, centered on your match.
- Scan faster. Results are grouped by machine in a fixed order, so a slower
  machine never reshuffles the list, and the selection stays on its row as
  answers arrive. Rows show the agent's icon, a status mark only when it needs
  you, and each space's name in a color of its own. Matched words are in the
  accent color, and snippets start at the first match.
- Snippets drop terminal art and Markdown markers, and old sessions show a date
  instead of "123d ago".
- Upgrade the command on every machine (`uv tool install --force`) and copy the
  mod's `main.js` and `mod.json` into the app again.

## 0.15.0 - 2026-11-09

- Search both terminal servers from either side. The Herdr app's OmniSearch
  now lists the herdr TUI's agent panes next to the app's terminals, each
  tagged "app" or "TUI", and the TUI's live search lists the app's terminals,
  marked "in the app", on this machine and on saved machines.
- Never start a session twice. Before a resume, OmniSearch re-reads both the
  TUI and herdr-core on that machine and focuses the session where it runs: a
  Claude Code session in a TUI pane no longer looks idle to the app, and one
  in the app no longer looks idle to the TUI. A terminal the app doesn't show
  counts too, and so does a TUI pane whose command resumes a session it never
  reported. A second start of one session within 30 seconds is refused, and
  the app no longer starts a session when its check failed.
- Focus across the two. Enter on a TUI pane in the app focuses the app
  terminal mirroring it, or selects the pane in the TUI and says so. Enter on
  an app terminal in the TUI focuses the Herdr pane mirroring it, or says where
  it runs. Mirrors made by `herdr-mirror` are never listed as rows of their own.
- Search old sessions on every saved machine from the TUI's archive search,
  and resume one on its own machine.
- Upgrade OmniSearch on every machine: the plugin with `herdr plugin install`,
  and the command for the app with `uv tool install --force`.

## 0.14.0 - 2026-10-31

- Search the Herdr app too. The app runs its terminals in herdr-core, not in
  Herdr, so OmniSearch now reads herdr-core's terminals as well: their screens,
  their agent and status, and for Claude Code and resumed sessions, the
  conversation behind them. Only screens are read, so an agent is never
  scrolled. A new mod in `omnisearch/` opens a popup on
  Ctrl+Shift+F that searches those terminals on this computer and on every
  connected machine, focuses the one you pick, and with Tab finds an old
  session and resumes it in the space it ran in. Install the command with
  `uv tool install git+https://github.com/dmnkf/herdr-omnisearch` on each
  machine, then add the mod from the app; the README says how. A session
  resumes through the agent's launcher in the app's `programs.json`, and an
  agent the app started behind a shell or a wrapper is still recognized.
- Add `herdr-omnisearch app-search`, which prints those results as JSON for the
  mod. Herdr's own pickers never list herdr-core terminals, since Herdr can't
  focus them.
- Let the Herdr plugin and the command for the app share one machine. The app's
  terminals live in their own `app-index.sqlite3`, so no plugin version prunes
  or lists them. Both share the session catalog, and an older version no longer
  re-indexes sessions a newer one indexed.

## 0.13.2 - 2026-10-27

- Keep typing fast while a word is half typed. Choosing the word to highlight
  in each snippet scored every word of the matching message by edit distance;
  a word that starts with what you typed now wins without that, since no
  edit-distance match can outscore it. On a real catalog the slowest keystroke
  dropped from about 50 ms to 14 ms in live search and from about 70 ms to
  15 ms in archive search. Results are unchanged.

## 0.13.1 - 2026-10-27

- Rank an agent pane whose name matches what you type first, ahead of panes
  that only show the words on screen. Hyphenated names match their parts, so
  `coverage fix` finds the pane named `wbe-data-model-coverage-fix`.

## 0.13.0 - 2026-10-27

- Find a live agent pane by anything said in its session, not only by what its
  screen shows. The live picker and `herdr-omnisearch search` also search the
  archive catalog for the sessions running in your panes, show the matching
  line, and focus that pane on Enter. Panes whose screen or name matches still
  come first. Opening the live picker refreshes the catalog when it is more
  than a minute old. This needs archive indexing turned on.
- Show each agent pane under its own name. A pane without a Herdr label was
  listed by its id, such as `wM:p6`, so two agents in one workspace looked the
  same. Rows now show the terminal title, the Herdr agent name, or the name
  Claude Code keeps in `~/.claude/sessions/<pid>.json`, and all three are
  searchable.
- Fix archive search failing on several words with a typo, such as
  `omnisearch catalgo`. The fallback query was invalid, and it also swapped
  correctly spelled words for near misses. A word shorter than four letters no
  longer makes the fallback give up.
- Fetch message text only for the archive sessions a search shows, which takes
  about a fifth off each archive search.

## 0.12.1 - 2026-10-21

- Read an archive section with a name of your own by its `kind`. A section
  such as `[archive.work]` with `kind = claude` and its own `sessions` used to
  index nothing; it is now cataloged as Claude history. A section with
  `kind = codex` also reads its own `thread_names` file, and an empty
  `thread_names =` no longer stops the index run.
- Keep the omp session id from the session header as written, so
  `omp --resume` gets the id omp recorded even when it contains `_`. Only an id
  taken from the file name still drops its `<timestamp>_` prefix.
- Hide a turned-off agent from explicit agent filters too. `a:codex` in the
  archive picker and `archive-pick --agent codex` no longer list the sessions
  of an agent with `enabled = false` or one left out of `agents =`, the same as
  a search without a filter.
- Move archive transcript parsing and catalog maintenance into their own
  modules. Indexing, search and the catalog behave as before.

## 0.12.0 - 2026-10-21

- Add oh-my-pi (`omp`) to archive search. Its sessions under
  `~/.omp/agent/sessions/` are indexed like the other agents' and resume with
  `omp --resume`, and its subagent and advisor transcripts stay out of the
  results. (#4 by @RONNCC)
- Turn one archive agent off with `enabled = false` under its
  `[archive.<agent>]` section. Its sessions are hidden from search and paging
  but kept in the catalog, not moved to `archive-catalog-absent/`, and
  `enabled = true` shows them again without re-indexing. (#4 by @RONNCC)
- Fix the archive catalog growing without bound. Re-indexing a changed session
  kept every earlier version of its messages, and sessions whose history file
  was deleted kept theirs too, although search never showed either. One
  long-used catalog had reached 503 MB for about 16,000 searchable messages.
  Indexing now deletes superseded messages and moves the messages of vanished
  sessions to the `archive-catalog-absent/` directory next to the catalog, one
  gzip file per export, so their text is kept but no longer searched. Each file
  is written to disk before the catalog deletes its messages, and a failed
  delete removes the file again.
- An existing catalog is cleaned up once on the next index run. Superseded
  messages and tables left by older releases are removed and the file is
  vacuumed. On a copy of that catalog this went from 503 MB to 26.7 MB and
  exported 175,448 messages of 721 vanished sessions (36 MB of gzip). Archive
  searches in a fresh process went from a 137 ms median and 523 ms p90 to 26 ms
  and 60 ms; repeated searches went from 98 to 22 ms at p90. Free pages are
  vacuumed again once they make up a quarter of the file. Open pickers keep
  answering while this runs. The cleanup waits while the disk has less free
  space than the catalog plus 64 MB, and a failed cleanup no longer stops
  indexing.
- An agent whose history listing comes back empty, for example an unmounted
  folder or a missing `opencode.db`, keeps its catalog sessions for that run
  instead of having them all exported and removed.
- Build archive results faster. A query word that appears in a message is no
  longer compared against every other word in it, and control characters are
  stripped in one pass. In a test catalog of 16,000 long messages, two-word
  queries went from 240 to 310 ms down to 13 to 16 ms.
- Open both pickers faster. A picker now loads only the modules its first
  screen needs, parses only its own command line instead of building every
  subcommand, starts its background refresh once the first screen is drawn,
  and its pane starts Python directly instead of going through the
  `bin/herdr-omnisearch` launcher. From starting the pane to a complete first
  screen, the live picker went from 45 to 29 ms and the archive picker from
  44 to 28 ms (medians of 20 runs), and from 49 and 52 ms to 33 and 32 ms with
  cold caches.
- Archive results now follow each keystroke. Typing no longer waits for
  100 ms of quiet before searching, and keys typed together still run one
  search. On the cleaned-up catalog a keystroke that searches went from 108 ms
  to 8 ms at the median and from 122 to 21 ms at p90.

## 0.11.2 - 2026-09-25

- Open the pickers faster. The `open-live` and `open-archive` actions now call
  `herdr plugin pane open` directly instead of starting Python only to send
  that request, which saves 40 to 75 ms on every open.

## 0.11.1 - 2026-09-25

- Fix the live index growing without bound. The fuzzy-search vocabulary kept
  every word that ever appeared in a pane, so busy machines reached hundreds
  of megabytes to over a gigabyte for a few dozen panes. Searches slowed to
  about 100 ms per keystroke, and every refresh rewrote a huge file. Words no
  pane contains any more are now forgotten after each index run.
- An index that is already bloated, or still carries the archive tables
  removed in 0.7.0, is rebuilt from the panes on the next run. That takes about
  a second and brings it back to a few megabytes. Free pages are vacuumed once
  they make up a quarter of the file. The archive catalog is not affected.

## 0.11.0 - 2026-09-25

- Restyle both pickers after Herdr's session navigator. Rows use Herdr's
  status dots (`●` working, blocked and done, `○` idle, `·` unknown) in its
  colours instead of bracketed states, and machines, workspaces and panes form
  a `▾` / `├──` tree. Paths and counts sit quietly on the right, and the
  selection is a single accent bar.
- The search line reads ` / query`, with a placeholder when empty and the
  result count on the right. A two-line footer shows the selected row and the
  key hints. The mode banner and help line are gone, and matching text still
  shows below the list.
- The popup fills the pane area. Herdr sizes plugin popups within the panes,
  so unlike its own navigator it cannot cover the sidebar.

## 0.10.1 - 2026-09-25

- Open the live and archive pickers as a centered popup (80% of the screen),
  like Herdr's own session navigator, instead of a zoomed overlay that takes
  over the active pane. Popups need Herdr 0.7.4, which the plugin's minimum
  version already covers.

## 0.10.0 - 2026-09-25

- Type what you are looking for. In live search, a word that starts the name
  of a machine or an agent, or names a status (`working`, `blocked`, `idle`,
  `done`), also counts as that filter. So `billing work` finds billing panes
  on the workbox machine, and `codex blocked` finds blocked Codex agents on
  every machine, even though those words do not appear in the panes.
- Such a word still matches as text too (the exact word), and rows matching
  the filter rank first. The filters apply inside the SQL search, so results
  stay complete however large the index grows.
- The picker shows how it read the query next to what you type, for example
  `→ workbox (machine) · text: billing`.
- `@name` and `#name` filter by machine and workspace when they name one, and
  otherwise stay text, so `#3845` or `@pytest.fixture` search as typed. The
  `machine:`, `agent:`, `status:`, `workspace:` and `cwd:` filters accept `m:`,
  `a:`, `s:`, `w:` and `c:`.
- Compound names are indexed with their parts, so `api` finds `api-server`.
  Queries keep whole words, so typo tolerance for compound words is unchanged.
- With `--local-only`, words are never read as machine names.

## 0.9.1 - 2026-09-25

- Read OpenCode history only from its SQLite database (OpenCode 1.2 and
  newer), and drop the reader for the older JSON storage and its `storage`
  option. To upgrade an OpenCode older than 1.2, run a 1.2.x release once
  (`opencode db migrate`), because later releases no longer migrate the old
  files.

## 0.9.0 - 2026-09-25

- Search OpenCode conversations in ArchiveSearch, next to Codex and Claude
  Code. OmniSearch lists top-level sessions read-only from OpenCode's storage
  (its SQLite database, or the JSON files of older releases) and reads each
  changed session with `opencode export`. Subagent sessions are skipped;
  archived sessions are included. Resume runs `opencode --session <id>` in
  the session's directory.
- Exports are written to a temporary file, because OpenCode cuts off output
  sent to a pipe at 64 KiB.
- A session whose export fails keeps its previous catalog entry and is
  retried on the next refresh. An unreadable OpenCode database leaves
  existing entries in place. One run stops exporting once `opencode` turns out
  to be missing or keeps timing out, and spends at most ten minutes on
  OpenCode, so it cannot block Codex and Claude refreshes.
- `opencode` is found on PATH or in its usual install locations (`~/.opencode`,
  `~/.bun`, Homebrew, npm global). `doctor` shows which binary is used, and
  `[archive.opencode]` accepts `database`, `storage` and `export` overrides.
- The default `agents` list is now `codex, claude, opencode`. Configs that set
  `agents` explicitly need `opencode` added.

## 0.8.1 - 2026-09-25

- Stop long row titles from running into the path column. Titles now end in
  `…` before the column, and long paths keep their final directories, where
  worktree names usually are.
- Pin top matches only when hits span more than one machine. Previously a
  query matching a single machine showed every hit twice.
- Pane rows under a workspace header no longer repeat the workspace name. The
  preview header still shows the full path. This also applies to
  single-machine setups.

## 0.8.0 - 2026-09-25

- Search every machine at once. When Herdr has saved SSH machines
  (`herdr machine add`), OmniSearch pulls each machine's live index over SSH
  and merges it into the picker. The tree gains a machine level above
  workspaces, and a query pins the five best hits across all machines above
  the tree. Each machine gets its own result limit, so a busy host cannot
  crowd out the others.
- Selecting a result on another machine focuses that exact pane on its server
  and shows a toast. Herdr does not let other processes switch the client's
  selected machine, so select it in the sidebar or with `prefix+w` to land
  there.
- Every machine keeps indexing its own panes with its own config. The merging
  machine reads each remote's `export`, which returns that session's own rows
  and never re-exports synced ones. It refreshes the remote index first when
  the remote watcher is not running. Remotes need OmniSearch 0.8.0 and
  `python3`. The SSH command is a single line, so any login shell works,
  csh included.
- New commands: `export`, `sync-machines`, `machines`. There is a new
  `sync-machines` plugin action and a `machine:` query filter. `--local-only`
  on `search` and `pick` restores single-machine results. `doctor` reports
  per-machine sync state.
- New `[machines]` config section: `enabled`, `exclude`, `sync_seconds`,
  `ssh`, `connect_timeout_seconds`, `timeout_seconds`. The watcher refreshes
  machines every `sync_seconds` in the background. A machine that cannot be
  reached keeps its last rows and is marked offline. A remote that cannot read
  its own Herdr server is marked stale. A malformed export fails only its own
  machine, and a failing `herdr machine list` never drops synced rows.
- Single-machine setups are unchanged. Search results and the picker stay
  exactly as they were. The picker does no machine work, and the watcher checks
  for saved machines at most every five minutes. `enabled = false` turns that
  off.
- Fix live tree grouping for panes from different sessions that share a
  workspace id.

## 0.7.0 - 2026-09-20

- Remove the legacy `archive-index` window path: its command, SQLite tables,
  `max_files`/`since_days` config keys and doctor fields. Archive search is
  the catalog only. Existing databases keep their old tables untouched.
- Split the single `cli.py` into layered modules (settings, storage,
  textmatch, live_index, archive_catalog, render, navigate, picker, watcher,
  cli). No command or flag changed apart from the removed legacy ones.
- Tests default `HERDR_PLUGIN_STATE_DIR` to a temporary directory so a plain
  test run can no longer purge the real plugin state.

## 0.6.11 - 2026-09-20

- Read live panes in `ansi` format over the socket and drop `herdr agent read`,
  so indexing no longer scrolls idle agent panes to harvest alternate-screen
  history. Full index sweeps drop from ~20s to well under a second; live text
  from full-screen agents shrinks to the retained rows. (#2 by @mkpoli, fixes
  #1 and #3)

## 0.6.10 - 2026-09-20

- Hide Codex subagent sessions, such as guardian approval reviews, from
  archive search using the session metadata instead of prompt text.

## 0.6.9 - 2026-08-31

- Search persisted Herdr workspace names with normal archive queries and rank
  workspace matches ahead of conversation-only matches.
- Refresh workspace renames without reparsing unchanged session histories.

## 0.6.8 - 2026-08-22

- Center live previews on the latest matching terminal line so agent replies
  remain visible when prompts contain the same search term.

## 0.6.7 - 2026-08-12

- Keep stale catalog refreshes reliable when archive panes are force-closed.

## 0.6.6 - 2026-08-12

- Render archive input immediately and search once after a short typing pause.
- Keep the first two typed characters index-free, then use bounded exact/prefix search.
- Defer catalog refreshes until the picker closes and bound result enrichment.

## 0.6.5 - 2026-08-07

- Ignore inactive exact vocabulary when falling back to typo-tolerant search.

## 0.6.4 - 2026-08-07

- Exclude remaining task, goal, reasoning, shell, skill, and routing envelopes.

## 0.6.3 - 2026-08-07

- Exclude structured approval decisions from conversational content.
- Hide sessions without a substantive latest-turn preview from empty browsing.

## 0.6.2 - 2026-08-07

- Exclude legacy tool, shell, skill, and approval wrappers from content search.
- Prefer substantive chat turns over reconnect greetings in session previews.

## 0.6.1 - 2026-08-07

- Keep archive chat summaries clear of the fixed cwd display column.
- Exclude interruption and local-command control messages from chat previews.

## 0.6.0 - 2026-08-07

- Index bounded user and assistant turns instead of session metadata token bags.
- Show matching chat context and latest-turn previews in archive results.
- Keep exact and typo-tolerant content search fast with one disk-backed FTS index.

## 0.5.0 - 2026-08-06

- Add a persistent, incremental archive catalog with bounded per-file memory.
- Search all archive dates without rebuilding history windows during typing.
- Make 14-day browsing instant and prioritize title matches over incidental paths.

## 0.4.6 - 2026-08-05

- Return cross-window title and session metadata matches immediately instead
  of blocking on a full 14-day content-index rebuild.
- Resume metadata results directly and suppress the misleading `No matches`
  line while a search is still scanning.

## 0.4.5 - 2026-07-30

- Continue cross-window metadata ranking when the active window contains only
  a lower-quality space-label or path match.

## 0.4.4 - 2026-07-30

- Assign archive windows by session creation time instead of mutable file
  modification time.
- Prefer title and session-id matches across all windows over newer incidental
  path matches.

## 0.4.3 - 2026-07-30

- Continue archive searches through older 14-day windows when the active
  window has no direct match, using metadata first and content only as needed.
- Bound individual archive records before decoding so unusually large history
  entries cannot cause large indexing memory spikes.

## 0.4.2 - 2026-07-30

- Keep only one calendar-aligned archive window in the index, defaulting to the
  newest 14 days, with left/right picker navigation to older/newer windows.
- Filter source files before parsing and stream archive rows and token metadata
  into SQLite so index memory stays bounded.

## 0.4.1 - 2026-07-24

- Reap index rows, staleness markers, and watcher state of sessions whose
  Herdr socket no longer accepts connections.
- Make purge stop every session's watcher and remove all lock and log state.
- Tolerate WAL sidecar files vanishing while concurrent processes checkpoint.

## 0.4.0 - 2026-07-24

- Scope the live index, watcher, and background indexing per Herdr session so
  concurrent sessions on one machine no longer overwrite each other's rows.
- Filter search and the pickers to the current session by default; add
  `--all-sessions` and route cross-session focus and rename through the
  originating session's socket.
- Stop legacy pre-session watchers on upgrade before they can rebuild the
  shared table.

## 0.3.6 - 2026-07-23

- Parse watcher lock metadata correctly when reporting or stopping its process.
- Use the kernel-owned watcher lock as the health-check liveness source.

## 0.3.5 - 2026-07-23

- Use prefix-first live and archive keybindings as the portable installer defaults.
- Add explicit installer overrides for direct macOS command-key bindings.
- Document the manual keybinding step required after a managed GitHub install.

## 0.3.4 - 2026-07-23

- Serialize the first-start database migration with a file lock and repair
  self-referential index symlinks left behind by interrupted migrations.
- Replace stale-lock heuristics for background indexing and the watcher with
  kernel-owned locks that release automatically when their process exits.
- Run CI on macOS in addition to Linux.

## 0.3.3 - 2026-07-23

- Force managed live and archive panes to use the native interactive picker.
- Avoid immediate overlay exit when terminal capability detection selects noninteractive mode.

## 0.3.2 - 2026-07-23

- Create missing plugin-state parent directories before opening SQLite.
- Repair private directory, database, and SQLite sidecar permissions before use.
- Report broken links and invalid database paths with actionable diagnostics.
- Preserve existing database content during state repair.

## 0.3.1 - 2026-07-23

- Initial public release.
- Search and navigate live Herdr workspaces, panes, and archived sessions.
- Provide a native terminal picker, event-driven refresh, and health diagnostics.
- Use the Herdr 0.7.5 agent CLI for canonical identity, reads, focus, and starts.
- Preserve socket-based topology, shell-pane access, plugin panes, and events.
- Add explicit native and shell archive launchers for wrapper compatibility.
- Correct archive matching when process detection and session providers differ.
- Keep background jobs pinned to the active Herdr-managed plugin checkout.
