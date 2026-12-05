# Changelog — Game Center

Versions follow `VERSIONING-STANDARD.md`: `plugin.yaml` names the release target, and every build
carries the real identity (version · commit · date · dirty) from `version_stamp.py`, surfaced at the
top of Game Center's Settings and at `GET /v1/version`.

## 1.0.1 — 2026-12-04

- Game discovery asks Hermes for its home on every scan (`hermes_constants.get_hermes_home()`) and no
  longer reads `HERMES_HOME` or `HERMES_PROFILE` itself, so in a gateway serving several profiles each
  profile finds only its own installed game plugins. The two developer scripts follow the same rule,
  and guard tests fail if shipped code reads either variable again. (Catalog review, PR #154026.)

## Changes between the 1.0.0 review and the 1.0.0 tag (`bd84046`)

- Seen in the lobby now includes signed-in people connected to the Hall. The Games page says when
  nobody else is online.
- The side pane remembers game chips across tabs, retries failed table opens on a later Hall poll,
  and keeps waiting for an accepted incoming invite when another table opens. Leaving during an
  open keeps the room closed, and the invite bell shows the reason when Open fails.
- Invite cards keep their controls when other cards move or a new invite follows a quiet spell.
  The Hall announces replacement offers while their buttons are paused. Pair cooldown checks use
  an index on both players.

- The side pane lets you pick which accepted games to search and opens your table when someone accepts.
  Replacement invitations pause their answer buttons for 1.5 seconds. After a decline the lobby waits
  at least three seconds before offering that pair another game. Match events appear in the shelf log.

- **Bug hunt 3: 23 fixes, each with a regression test that fails on 6e59ea7.**
  - *Online lobby and account (shelf/, online/):* a changed sign-in key or server reopens the Hall
    session instead of keeping the old one; exporting two accounts with the same name keeps both files,
    and a failed export leaves no `.json.tmp` key behind; a search that runs out, or appearing offline,
    ends the search and withdraws its match offers; declining after the deadline expires the request
    instead of stamping a cooldown; match offers no longer count toward the eight-an-hour invite limit;
    the first open syncs the Hall's game choices from the server; the lobby's search line ("Bea passed
    on Chess. Still looking.") reaches the Hall snapshot as `you.looking_text`; a slots spin reports the
    row the wallet saved, comeback bonus included. Guards in `tests/test_online_*.py`, `test_bailout.py`.
  - *Games:* blackjack hints no longer split fours or fives; a shoe rebuilt mid-hand leaves out the
    cards on the table; mafia bots never vote for themselves or a known partner, and a typed `3` picks
    Player 3; the slots pay table is priced at the bet on screen. Guards in
    `tests/test_blackjack_reshuffle.py`, `test_blackjack_hint_pairs.py`, `test_mafia_bot_votes.py`,
    `test_slots_paytable_bet.py`.
  - *Desktop:* the pane poll never stacks reads and slows to every 5 s while hidden; an invite still
    notifies while searching or inside a game's twenty-minute window; answering in the Hall clears the
    status-bar invite at once; the search line is drawn under the search; one failed read is a small
    line, not a blank pane; the two sound switches and Settings agree; an error note stays with the
    invite it was about; the version chip reads version · commit · date. Guards in
    `tests/invite_rework_harness.cjs` and `tests/test_about_version.py`.

- **The see-through slot machines over the chat show only their X and sound switch.** The spin button,
  the switches, the machine picker and the backdrop's own settings were drawn there but could not be
  used. They now live only where they work (the Games page, Settings). The X turns "Show as backdrop"
  off everywhere, and the X and the sound switch now take a click over the chat.
- **An invite reaches the person wherever they are.** A play request was only visible on the Games page
  (the Hall's request cards) and in the Play with people card, so somebody reading their chat had no way
  to know a person had asked them to play until they went looking (owner, 2026-11-19: *"make sure it
  actually pops up on their screen no matter where they are instead of requiring them to be in game
  center"*). The request is drawn in the **status bar** now — *"Ada invites you to Connect 4"* with
  Accept and Decline — and the titlebar's right cluster carries the same line when the status bar is not
  there; both are contributions to SDK areas this plugin already renders into, and nothing reads or
  styles the host's markup. Accept answers the request, opens the table the lobby seated and goes to it;
  Decline answers no. One shared poll behind both surfaces: 3 s while a request is waiting, 8 s when
  none is, none while the window is hidden, and the Hall's own 3 s read feeds the same store. Guards:
  `tests/table_ui_harness.cjs` (`inviteBellContract` — fails against the old bundle, and so does the
  status-bar inventory in `paneContract`).

- **The review guards skip a virtualenv left inside the tree.** `test_resilience` (every state file
  written through a temp file) and `test_catalog_review_guards` (no hardcoded Hermes home, and the
  network section names every host) walk `*.py` under the repo, and a `.venv`, `venv` or
  `site-packages` folder there made them fail on third-party code — someone else's `Path.home()` or
  registry URL. All three now skip those paths. Proved by hand: a throwaway `.venv/probe.py` with a
  `Path.home()` and a third-party URL failed both files, and passes with the skip in place (the probe
  is gone).

- **`POST /log` refuses a body over 8 KB instead of parsing it.** The route declared its body as a
  parameter, so FastAPI read and parsed whatever arrived before the handler ran — 20 multi-megabyte
  frames a minute were all decoded, and a page could make the plugin chew on them (disk stayed safe:
  lines are trimmed to 300 characters and the file rotates at 1 MB × 3). The route reads the request
  body itself now, with the cap in front of the parse (`413`-style answer
  `{"ok": false, "reason": "too_big"}`), and the parse is a straight `json.loads`. The REST watch
  learned to wrap a coroutine handler (a plain wrapper hands the host the coroutine object as its
  response). Guards: `tests/test_desktop_logging.py`
  (`test_a_report_too_big_to_be_one_line_is_refused_before_it_is_parsed` — a real FastAPI app through
  `TestClient`, fails against the old route).

- **The 120-second backoff step runs.** `Online._fail` capped the failure count at
  `len(BACKOFF_SECONDS) - 1` and then indexed `BACKOFF_SECONDS[fails - 1]`, so the fourth entry could
  never be read: a server that stayed down was retried every 60 s forever, not the 15, 30, 60, 120
  the network section promises. The count is capped at the length now. Guards:
  `tests/test_online_source.py` (`test_the_backoff_reaches_the_documented_two_minute_wait` — fails
  against the old `_fail`).

- **Your pet rides on your own row in "Seen in the lobby".** The row was matched against the local
  players.json name, but those rows are lobby accounts: signed in as "Potato" with a local name of
  "BlueWren", BlueWren's row wore the pet and Potato's had none. It is matched against the name this
  computer signed in as now. Guards: `tests/table_ui_harness.cjs` (`lobbyPetContract` — fails
  against the old row).

- **A held invite switch says why it is held, in words beside it.** The switch is disabled while
  another Hall action is still out, while the lobby refuses this computer's sign-in, and while the
  server has no Hall at all — and it said the same "Lobby not connected — Retry" for all of them, or
  nothing about the press that was out at all. Now `HALL_BUSY_NOTE` says another action is going
  through, `snap.error` says the lobby's own sentence when it refused the sign-in, and a server with
  no Hall says so with no Retry button that could never fix it; the reason also rides on the label's
  title and on `data-people-open-why` (`busy`, `refused`, `old-server`). Guards:
  `tests/table_ui_harness.cjs` (`switchReasonsContract` — fails against the old card).

- **Retry no longer reports "not connected" for a dial that is still running, and the sentence it
  leaves behind goes when the dial lands.** `/online/hall/retry` set
  "Not connected to the lobby yet — Retry" for every state that was not `live`, `connecting`
  included — a dial that had not had its two seconds was reported as a failure. The Games card then
  kept that sentence under a switch that had gone ON (nothing cleared it, and the Retry button is
  only drawn while the card reads not-connected, so there was no way back), and the Hall ignored the
  state the retry answered with, leaving the old "not connected" panel up until the next 3-second
  poll. Now `connecting` answers `Hall.JOINING` ("Joining the lobby now — one moment."), the card
  drops that sentence on the first read that comes back live, and the Hall paints the snapshot the
  retry answered with. Guards: `tests/test_online_hall.py`
  (`test_retry_says_joining_while_the_dial_is_still_running`) and `tests/table_ui_harness.cjs`
  (`retryStatesContract`), both fail against the old route and card.

- **A worker stuck in a connect is no longer orphaned by `stop()`, then revived by `start()`.**
  A connect still inside `Socket()` cannot be closed from outside (a stalled DNS answer ignores the
  socket timeout), so `stop()`'s join can time out. It cleared `_thread` regardless, and the next
  `start()` installed a fresh, unset stop event — which the worker left behind also read, so it came
  back to life and dialled beside the new one: two sockets, one Hall. Each worker now gets its own
  stop and dial events, handed to it at creation, and `stop()` keeps the thread reference when the
  join times out, so `start()` cannot install a second worker until the first has left. Guards:
  `tests/test_online_hall.py`
  (`test_a_worker_stuck_in_a_connect_is_not_left_dialling_beside_a_new_one` — fails against the old
  `stop()`).

- **A malformed server address is a dial that failed, not a worker that dies.** With the online
  address set to something like `http://host:99999` (a port typo, or a bad IPv6 literal),
  `urlsplit(...).port` raises `ValueError` inside the connect. The worker caught only `SocketError`
  and `OSError`, so the thread died with the state stuck on `connecting`: the Hall showed "Joining
  the Hall…" indefinitely, every 3-second poll spawned another doomed thread, and no line in any log
  said why. Anything the connect raises is now a failed dial — the reason is logged, the backoff
  applies, and the state moves. Guards: `tests/test_online_hall.py`
  (`test_a_malformed_server_address_is_a_failed_dial_not_a_dead_worker` — fails with an unhandled
  thread exception against the old `_run`).

- **A Retry or a sign-in pressed while a connect is in flight is no longer dropped.** `start()`
  refused to record the wake while `_dialling` was set, and that flag stayed true from the start of
  a connect attempt until the wait after it — so a press landing in that window (the Hall had
  already published `connecting`, or the attempt that follows a refused key) did nothing, and the
  worker then sat out the whole backoff: up to 8 s on a drop, 60 s after a refused key. The flag is
  gone rather than merely cleared: the wake is recorded whenever there is no live socket, and the
  attempt in flight is left alone to finish. Guards: `tests/test_online_hall.py`
  (`test_a_press_that_lands_mid_dial_is_not_lost` — fails against the old `start()`).

- **Reading the Hall no longer dials the lobby.** `GET /online/hall` and `GET /view` are polls —
  the Games card and the Hall panel each run one every 3 s while they are open — and both used to
  call `start()`, which woke the worker out of its own wait. The deliberate 60-second pause after a
  refused sign-in, and after a server with no lobby socket, was therefore never honoured: with a
  page open that was a TCP-and-HTTP dial (or a refused auth) every 1.5–3 s forever, and one
  `lobby socket:` line per attempt. `Hall.start(wake=False)` keeps the worker running without
  nudging it, and the two GET routes use it; a sign-in, a signup, Retry, `/online/on`,
  `/online/check` and every action on the Hall still wake the worker and dial at once. Guards:
  `tests/test_online_hall.py` (`test_a_read_of_the_hall_never_wakes_the_worker_but_a_press_does`,
  `test_the_two_read_routes_ask_the_hall_without_nudging_it` — both fail against the old
  `start()`).

- **A sign-in, a Retry and the Games page now dial a waiting socket at once, and the invite switch
  says why it is held.** Owner, 2026-11-18: *"it won't let me check Let people invite me"* — the box
  was disabled with its reason only on hover. Two causes. (1) `shelf/online_hall.py` `start()` — the
  one action behind the sign-in route, `GET /online/hall`, `GET /view` and Retry — returned the moment
  it saw a worker thread, so a socket the lobby had refused (state `off`, waiting 60 s), a server with
  no lobby socket, or a dropped line sat out its whole wait while every door that was supposed to
  redial did nothing; the switch stayed dead for up to a minute after a person signed in, and Retry
  could not shorten it. Every wait in the worker is now interruptible: `start()` sets a dial-now flag
  and the worker (woken within 200 ms) dials immediately with a fresh backoff, while a connect attempt
  already in flight is left alone. `retry()` also answers with the state the dial reached (bounded at
  2 s) instead of the "connecting" snapshot taken before it, so `/online/hall/retry` no longer reports
  "not connected" on a lobby that is up. (2) Play with people's switch carries the reason as visible
  text beside it — "Sign in above first." / "Lobby not connected — Retry" — with the Retry button, and
  `data-people-open-why` for the page and the tests. Guards: `tests/test_online_hall.py`
  (`test_signing_in_again_dials_a_refused_socket_at_once`,
  `test_retry_answers_with_the_state_the_dial_reached` — both fail against the old `start()`),
  `tests/table_ui_harness.cjs` (the held switch says why beside it, Retry posts `/online/hall/retry`,
  a live switch offers none) and `tests/test_table_ui_contract.py`.
- **A diagnostic log that catches problems, memory included.** Game Center now keeps `game-center.log`
  (1 MB × 3 files) in its own data folder: unhandled REST and hook errors with tracebacks, requests
  slower than 2 s, the lobby socket's connect / disconnect / reconnect, and one health line every
  5 minutes (RSS, threads, open lobby sockets) that warns when memory grows on 6 samples in a row by
  more than 50 MB. Keys and tokens are masked, tracebacks included. A self-hosted lobby server writes
  the same lines to its own logger (journald). The Games page and the side pane report their own
  crashes and five-minute heap samples to a rate-limited `POST /log` (20/min) — never the host app's
  errors, never its markup. Stdlib only; [TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) reads every line.

- **Find match: four ways an offer could outlive the choices behind it.** From huddle round 12's read of
  the server (lane F). (1) A person who was also looking for a game counted as a candidate even after
  turning that game off — the search row outlives the twenty-minute accept it opened — so an offer went
  out that nobody could take (`_partner_for` now asks `accepts()` first). (2) Changing a search left the
  old offer pending and the seeker "mid-offer", so the new game was never asked: replacing a search now
  withdraws (same lock, `cancelled`) any offer for a game no longer searched, before pairing again.
  (3) Playing a game already chosen with the master switch off overwrote the standing choice with the
  twenty-minute window, and the chip was gone when the window ended: `availability_games` gains
  `standing` (migrated and backfilled), `set_game_window` keeps the choice under the window, and
  `clear_expired_windows` restores `enabled = standing`. (4) The offer card now carries `from_id` /
  `to_id`, only `to_id` may accept, and a no from the seeker is a **withdrawal** (not somebody else's
  decline) that asks the next person at once. Also: a looking ack carries the authoritative `prefs`
  (with `until`) and `shelf/online_hall.py` applies it, so a Play's twenty-minute accept shows at once
  instead of waiting for a reconnect; and turning a game chip on with the master switch off turns the
  master switch on with it, so a chip shown on really accepts (an explicit `open` in the same frame
  still wins). Guards: `tests/test_online_matchmaking.py`
  (`test_a_search_that_turned_the_game_off_is_not_asked_for_it`,
  `test_changing_the_search_withdraws_the_offer_it_stops_covering`,
  `test_a_standing_choice_survives_playing_it_with_the_switch_off`,
  `test_the_seeker_withdraws_their_own_offer_and_the_next_person_is_asked`,
  `test_a_looking_ack_carries_the_prefs_it_changed`), `tests/test_online_requests.py`
  (`test_turning_a_game_on_turns_the_master_switch_on`) and `tests/test_online_hall.py`
  (`test_a_looking_ack_sets_the_switches_it_came_with`, `test_turning_a_chip_on_puts_the_master_switch_on`).
- **Blackjack can be asked for in Find match.** `online/requests.py` `REQUESTABLE` listed every board
  game and left blackjack out, so a Find match chip for it could not exist and neither the desktop
  lobby nor the website's Hall offered one - two PCs could not meet for Blackjack, which is the owner's
  own test (owner, 2026-11-18). Blackjack is on the chips now, in `REQUESTABLE`, in
  `desktop/src/72-lobby.js` `LOBBY_GAMES` and in the website's `REQUESTABLE_GAMES`; the matched table is
  the two-seat blackjack one T9 built (both seats human, the person who asked in the first seat, the
  other beside them, a 10,000-chip stack of each person's own inside the table and no wallet opened).
  Slots stays out: it has no table to sit at. Also: the lobby comment said the server's chat constant is
  `CHAT_DAYS`; it is `CHAT_KEEP_DAYS`. Guards: `tests/test_online_requests.py`
  (`test_a_blackjack_request_is_accepted_and_seats_two_people_against_the_dealer`,
  `test_slots_cannot_be_requested`), `tests/test_online_lobby2.py`
  (`test_find_match_can_seat_a_blackjack_table`, and the two list-mirroring tests) and
  `tests/table_ui_harness.cjs`.
- **A Sea Battle fleet no longer leaks through the move list.** The boards were drawn per viewer, but
  every ply is written down as its text, and the picture handed the whole list - plus the mover's own
  legal list - to the other seat and to anybody watching. `place carrier b2 h` is a fleet, so the other
  player could rebuild one from moves alone (huddle round 9, found in `kit.py` `Table.picture`). A game
  can now define `public_move(text) -> bool` and the kit drops every ply it calls private from `moves`,
  blanks `last` when it is private, drops a refusal record that names a private proposal, and gives a
  named viewer who is not the seat to move only the public entries of `legal`. Sea Battle's answer is
  `fire …` and nothing else. Games without the hook are unchanged. Guards:
  `tests/test_seabattle_private_moves.py` (Black and a watcher hold no placement and no fleet hull
  mid-placement, White still gets her own next placements, and both keep every shot).
- **The over-chat slot rests when nothing is happening.** The status chip that feeds the see-through
  machine asked the shelf for `/jackpot` every 600 ms for as long as it was mounted - about a hundred
  reads a minute of a file that only changes while a turn runs, per view of the machine, whether or not
  anything was happening (owner, 2026-11-18: "something that works without being noticeable"). Every
  view in `desktop/src/19-jackpot-overlay.js` now shares one poll loop: 600 ms while the focused chat
  is working (`host.state.busy`, read the way the wait pane reads it), while a new spin is on the feed,
  and for the three seconds after either ends - because the payout lands just after the turn does - and
  a resting 5 s otherwise. A turn starting is read at once rather than at the next beat, a hidden
  window is not polled at all (and reads once when it comes back), and a host with no busy atom keeps
  exactly the old 600 ms. The `message.start` pull and its 400 ms follow-up are unchanged, as is the
  `/jackpot/visible` report. Guards: `tests/jackpot_overlay_poll_harness.cjs`, which counts the reads
  on a fake clock instead of waiting for them.
- **No default player name, and a Suggest a name button wherever a name is asked for.** The suggestion
  came from the local player id, which is "local" on every computer, so every PC was offered the same
  name and the welcome asked a question whose answer was already written in (owner, 2026-11-18:
  "There should not be a default user, but we can add a user name generator"). The welcome, Settings
  and the online sign-in open with an empty box now; each carries **Suggest a name**, and every press
  asks the shelf for a fresh one (`GET /name/suggest`, `shelf.who.random_name`, drawn locally from the
  same word lists and already passing `name_problem`). The setup payload's `suggested_name` stays for
  an older desktop and is always `""`. Guards: `tests/test_name_generator.py` and
  `tests/test_name_suggest_ui.py` (plus the welcome contract in `tests/table_ui_harness.cjs`).
- **The Play pane always opens on the right of the chat.** The host adopts a contributed pane once and
  then remembers where the person put it, so a pane that had ever been dragged elsewhere - or that a
  host update re-homed into the wrong group - stayed wrong for good (owner, 2026-11-18: "#4 pane always
  right"). Its dock hint now carries `enforce: true`, which the host re-asserts on every boot's first
  adoption pass with no user-placement exemption (`enforceDockedPanes` in the Desktop's pane-shell
  store). On Windows the check is: restart the Desktop app, then look. Guards:
  `tests/test_play_pane_always_right.py`.
- **The Jackpot cabinet always shows all three reel rows, and Normal / Bigger / Biggest stay on one
  line.** The cabinet's content column is a flex column inside a fixed 720 px machine, so a taller
  panel below the reels was paid for out of the reel window - measured at 271 px against the design
  312, which cut the bottom row of the drum off (owner, 2026-11-18: "always 3 rows"). The window now
  keeps its own height (`flexShrink: 0`, `minHeight: cell x rows`, and `data-jp2-window-rows` so the
  number is measurable) and the control panel below it is the part that flexes and scrolls; the
  Classic cabinet's reel row is pinned the same way. The three size pills ride in their own
  non-wrapping row, so a narrow cabinet wraps the row as a whole instead of splitting them 2 + 1.
  Guards: `tests/jackpot2_fit.mjs`, which measures the window's layout height against `cell x rows` in
  the pane, the full view, the over-chat copy and at Biggest - and that file's copy section had been
  looking for markup the app no longer draws, so it is pointed at the real copy again.
- **The slot spins and pays points only for the chat you are looking at.** Every hook fires for every
  chat on the machine, so a workturn in a side chat, a delegated subagent or a review pane turned the
  owner's machine over while he was reading something else (owner, 2026-11-18: "slot spins and points
  ONLY for the chat the person is looking at"). The desktop now posts the chat on screen - the RUNTIME
  `host.state.focusedSessionId` the hooks carry, never the stored id - with its `/jackpot/visible`
  report, re-sent on every focus move and every 20 s; the wallet keeps it with a stamp, and a missing,
  different or older-than-a-minute report spins nothing and pays no points. A subagent (`parent_session_id`
  set) never spins. Bets: a tool call stays the smallest bet, your own message is one spin at least
  double the smallest and sized by what the turn before it cost, and an intermediate model reply pays
  points instead of spinning. A skip is logged once at debug so the match can be proved live. Guards:
  `tests/test_focused_chat_spins.py`.
- **The #games chat is the lobby's, or it takes no line at all.** The owner (2026-11-18): two PCs said
  hi and neither saw the other, because the column quietly wrote to this computer's own lobby whenever
  nobody was signed in. Signed out the box now reads *“Sign in to online play to chat”*, is closed, and
  posts nothing — no silent local save — and a server that does not answer says *“The online server isn't
  answering; your message wasn't sent.”* (`shelf/online_source.py` CHAT_DOWN). The column also stops
  drawing a chat it is not reading. Guards: `tests/test_online_lobby_chat.py`
  (`test_signed_out_the_games_chat_takes_no_line_and_saves_nothing`) and the signed-out case in *lobby
  chat column* in `tests/table_ui_harness.cjs`.

- **A #games post stays on the screen for 30 days, the same as the server keeps it.** The owner (2026-11-18):
  the chat is worth reading back. `LOBBY_POST_MS` is 30 days instead of one, so a three-week-old post is
  still drawn and only a line past the server's own window is dropped. Guard: the chat-window check at the
  top of *lobby chat column* in `tests/table_ui_harness.cjs`.

- **Get online: one card at the top of the Games page does the whole sign-in.** The owner (2026-11-18):
  the online steps were spread between the dock's Lobby tab and Settings and nobody could find the start
  of them. The card names the lobby it talks to and which Hermes connection this window is on (with
  **Open connection settings** when it is another machine), then the switch, the name (**Create my
  player** / **I have a player**, with **Suggest a name** when the build has the generator), **You are
  &lt;name&gt; online · Change my name · Sign out**, **Show my key** (masked until pressed, this computer
  only), **Save my account file** (a `GameCenter-<name>.json` in Downloads), and **Check online**. It
  folds to one line — *Online as &lt;name&gt; on &lt;host&gt; ✓ · Manage* — once everything works. The
  steps are one block (`onlineAccountBlock`, `62-pane-state.js`) drawn by the card and the pane, so the
  two cannot drift; **Change my name** posts to the lobby and repeats its own refusal (the 30-day rule)
  word for word, and the key has a local-only route (`GET /online/key`) that never appears in a snapshot.
  Guards: `tests/test_online_account.py` and the *get online card* contract in `tests/table_ui_harness.cjs`.

- **The Games page no longer carries backdrop Size and Visibility, and the side pane opens at 368 px.**
  The owner (2026-11-18): the slot machine settings on the Game Center main page "don't seem to work,
  maybe we should remove those", and "the right pane for the game center should default where it is
  now". The Games-page copies (and their `backdropSetSize` / `backdropSetVisibility` helpers) are gone;
  each cabinet's own size and opacity controls stay, and a bigger cabinet size still grows the backdrop.
  The side pane now opens at 368 px, the width the owner had dragged it to (was 720 px), and still
  drags from 300 to 1200 px. Guards: `test_pane_opens_where_the_owner_left_it` and the Games-page check
  in `tests/inference_autoplay_harness.cjs`.
- **The #games chat on the Games page is shared online, and The Hall has Check online.** Two PCs
  signed in as different players each said hi in #games and neither saw the other's (owner,
  2026-11-18): the column only ever wrote to this computer's own lobby file, though the lobby server
  has kept a shared #games chat for the website all along. Signed in online, the column now reads
  and posts the lobby's chat (`GET`/`POST /api/lobby/chat`, read at most every 3 s, refusals in the
  server's own words) and says "Everyone online reads this."; signed out it stays on this computer
  and says so. **Check online** on The Hall (also `/games online check`) walks each step: online
  play, the server, the sign-in key, the account, the lobby chat, then the Hall and who it lists,
  each marked OK or Fix with what to do. Guards: `tests/test_online_lobby_chat.py` (two PCs on a
  real local lobby read each other's lines; a down server and a refused line say why; Check online
  names the broken step) and the chat-label and Check online checks in `tests/table_ui_harness.cjs`.
- **The Hall recovers by itself after a lobby server outage, and says when the server is down.**
  A server host that dies without closing the socket (sentinel, 2026-11-18) left the Hall's socket
  open but silent: the Hall pinged every 20 s but never noticed that no answer came, so it could sit
  "live" on a dead line long after the server was back. It now dials again when nothing at all has
  been heard for 50 s. After two failed dials in a row the Hall says "The online server is not
  answering right now…" instead of "Joining the Hall…", and that line clears by itself once the
  server answers. Guards: `test_a_server_that_goes_silent_is_dropped_and_dialled_again`,
  `test_a_server_that_cannot_be_reached_says_so_and_clears_when_it_answers`,
  `test_two_halls_find_each_other_again_after_the_server_restarts`, and the down-server check in
  `tests/table_ui_harness.cjs`.
- **Second-opinion review fixes.** A blackjack stand or double that won, or a
  slot spin that paid, on a move whose table state could not be saved kept the payout while the
  table still held the move unplayed, so a retry paid it twice: the failed-save undo in `kit.py` now
  takes a payout back as well as returning a bet (`chips_reclaim` in `blackjack/game.py` and
  `slots/game.py`). A window that only got shorter or taller left the backdrop at its old height:
  the anchor now shares the window's size with the stage. And the backdrop's no-clicks rule now
  out-ranks the cabinet's own `!important` row rule. Guards:
  `test_a_win_is_taken_back_when_the_state_cannot_be_saved`,
  `test_every_chip_game_can_take_back_a_payout_for_a_lost_save`, and the height-only resize check
  in `tests/overchat_slot_live.mjs`. Known limit: the undo is the wallet's change during the
  request, so a spend on another table in the same instant would be counted with it.
- **Backdrop Size and Visibility on the Games page, and nothing in the backdrop takes a click.**
  Beside **Start Inference Slot Machine**: **Backdrop size** (100%, today's size and the smallest,
  to 200%) with **Normal / Bigger / Biggest** pills, and **Visibility** (5% to 100%, 50% by
  default). Both call the cabinets' own setters, the same functions their sliders use, so every
  surface shows one value; a size above 100% now grows the backdrop's room past the old 60% share,
  up to 95% of the window, and widens it past the chat column (it used to stop, so bigger looked the
  same). The cabinet's Small/Medium/Large pills are now Normal/Bigger/Biggest. And the backdrop is a
  picture: each copy is a whole cabinet whose buttons, sliders and pills switched clicks back on
  (80 elements, 32 of them catching clicks over the chat), so one rule inside our own elements now
  turns every click through. `desktop/src/70-home.js`, `desktop/src/78-overchat-slot.js`,
  `desktop/src/19-jackpot-overlay.js`, `desktop/src/19-jackpot2-layer.js`, `shelf/wallet.py`.
  Guards: `tests/overchat_slot_live.mjs` (no clicks inside the backdrop; size 2 draws bigger),
  section 8 of `tests/inference_autoplay_harness.cjs`,
  `test_the_backdrop_visibility_reaches_solid_and_starts_at_half`.
- **The Hall says when the lobby refused your sign-in.** A refused sign-in leaves the Hall
  'off' with online play still on, and the Hall told that person to "Turn online play on" — so
  they sat invisible to everyone with no clue why (two PCs, each signed in, neither saw the
  other). It now says the lobby did not accept the sign-in, that nobody can see you until you
  sign in again, and how (your name and the recovery key you saved, **I have a key**).
  `desktop/src/72-lobby.js`. Guard: the refused-sign-in check in `hallContract`,
  `tests/table_ui_harness.cjs`.
- **The backdrop stays at the top when the status bar is hidden.** It was drawn from a status-bar
  item, and Simple mode rests the Desktop's status bar hidden (so can a right-click), which dropped
  the machines into the slot under the message box. A stand-in now waits in the titlebar's right
  cluster, which the main window always draws, and draws only while the status-bar one cannot, so
  there is never a second copy. `desktop/src/78-overchat-slot.js`, `desktop/src/80-plugin.js`.
  Guards: `test_a_window_without_a_status_bar_still_draws_the_machines_at_the_top` and the
  `?nobar=1` checks in `tests/overchat_slot_live.mjs`.
- **The Inference Slot Machine switch explains what it now does.** The rename landed but the help
  line under it still said "One spin per message you send", the old behaviour and exactly the
  two-setting confusion the Games-page button was added to end; the Jackpot cabinet said it in a
  third set of words. Both cabinets now carry one line: **"One spin each time Hermes starts
  thinking, and only while this machine is on screen."** `desktop/src/18-slot-machine.js`,
  `desktop/src/18-jackpot2-machine.js`. Guard:
  `test_both_cabinets_explain_the_switch_with_the_behaviour_it_now_has` in
  `tests/test_backdrop_wording.py`.
- **Each person's hands are numbered among their own hands, in the note as well as on the felt.**
  With two people at the table the note counted every hand on the table, so Player 2's first and
  only hand was "Hand 2 of 2" (or "Hand 5 of 5" after splits), while the felt drew it as hand 1 of 1.
  `_advance` and the hit note now number a hand among its owner's hands (`_own_hand_number`), and a
  two-player draw names the person: `Player 2, Hand 1 of 1 draws: 18.` `blackjack/game.py`. Guard:
  `test_each_person_reads_their_own_hand_numbers` in `tests/test_blackjack_two_players.py`.
- **A shoe rebuilt inside a round is a new shuffle.** The shoe is shuffled from the table's own seed
  so a replay re-deals the same cards, but the seed was `f"{shoe}:{hands}"` and `hands` only moves at
  settlement: a rebuild inside a round reproduced the hand that round started with, from the same end
  of the same order, and dealt the same card again. A shoe count (`state["shoes"]`) is part of the
  seed now and is bumped on every rebuild, so the second shoe of a round is a different shuffle of
  the same deck and a replay still follows the same saves. Latent rather than live: a round only
  rebuilds a shoe it started with, which needs 52+ draws in one hand. `blackjack/game.py`. Guard:
  `test_a_fresh_shoe_is_dealt_inside_a_round_before_any_card_repeats` in
  `tests/test_blackjack_damaged_save.py`.
- **A settled hand cannot be played, or paid, a second time.** What was playable was decided from
  `phase` alone, never from a hand's own `done` flag, and `_settle_round` paid every hand in the list
  again whatever its `result` already said. A save that still read `phase: "play"` with a paid hand
  in it (a write cut short, a hand-edited file) let that hand take another card and collect again.
  `legal()` and `play()` now refuse a finished hand ("That hand is finished. Place your next bet.",
  a refusal the UI reads as one), and `_settle_round` skips any hand that already carries a result.
  Not reachable from the UI (the round goes back to `bet` in the same write), so this is defensive.
  `blackjack/game.py`, `dashboard/plugin_api.py`. Guard: `tests/test_blackjack_damaged_save.py`
  (`test_a_settled_hand_cannot_be_played_again`, `test_a_round_is_never_settled_twice`).
- **A repaired guest record is kept.** Player 2's table-only stack (`state["guest"]`) is written by
  `setup` alone, so a hand-edited or half-written save can read `players: 2` with no guest at all.
  `_guest()` rebuilt that record and returned it **without storing it**, so every caller worked on a
  throwaway: the guest's bets were free and their payouts vanished (the stack read 10,000 for ever).
  The repair is now written back into the state, so it is as durable as the read.
  `blackjack/game.py`. Guard: `test_a_repaired_guest_record_is_stored_on_the_table` in
  `tests/test_blackjack_two_players.py`.
- **Windows: the retry reaches the table state, and a save that fails costs no chips.** The Windows
  retry covered `setup.json` and `wallet.json` but not `state.json`, so a reader holding a table open
  turned a move into an unhandled error **after** the wallet had taken the bet: 100 chips gone, the
  table with no record of it, and a `state.json.tmp` left behind. `kit.write` and `kit.save` (and the
  remembered level) now swap through `shelf/filelock.replace`; a failed swap removes its temp file;
  and a command whose state cannot be written **puts the chips back** for every game that stakes them
  (`chips_now` / `chips_refund` in `blackjack/game.py` and `slots/game.py`). The dashboard's command
  route catches the `OSError` and answers "The table could not be saved … Nothing was staked" instead
  of a 500. The remaining bare swaps in `shelf/` (champions, directory, library, playbook,
  online_source, lobby, tournament, who) use the same retry, and the budget is now **about two
  seconds** (40 × 50 ms, was 20 × 25 ms = 0.475 s) in both `shelf/filelock.py` and
  `shelf/wallet.py`. Guards: `tests/test_save_retry.py` (a save that survives three refusals in
  every module, a bet and a spin refunded when the save never lands, the dashboard's words, the
  budget).
- **A solo table keeps its action row: Hint no longer disappears.** While a session was active the
  page dropped the whole row under the board because the row above already carried **Leave table**,
  and that row is where **Hint** and **Undo move** live. Blackjack is the only solo table that sets
  `hint_ok`, so the advice door vanished exactly where it was the only one. Only the duplicate
  Leave table is dropped now, and the row is drawn only when it holds something.
  `desktop/src/30-game-page.js`. Guard: `blackjackActionRowContract` in `tests/table_ui_harness.cjs`.
- **The dealer is never asked for a turn, whatever is in that seat.** A model in the dealer's seat
  used to be handed the play-out as if it were a decision: **two model calls per hand**, both inside
  the person's own request, and a model that answered anything but `stand` wrote a false "Referee
  said no" into the ledger for a seat it was never offered a move in. The dealer's cards are the
  house rules, not a choice, so `_defer_or_play` now plays them out inside the same request for
  every seat (built-in computer, Hermes model, plain house). The felt line is honest about it:
  `Dealer: Hermes model (follows house rules, instant)`, and the **Play vs my Hermes model dealer**
  button says the dealer has no decisions. A save left mid-dealer by an older build says "The dealer
  is playing its cards out." Guards: `tests/test_blackjack_dealer.py`
  (`test_a_model_dealer_is_never_asked_for_a_turn`, `test_a_model_dealer_leaves_no_turn_to_wait_for`,
  `test_the_model_dealer_line_says_it_follows_the_house_rules`) and `blackjackDealerContract` in
  `tests/table_ui_harness.cjs`.
- **"Inference Slot Machine".** The Games-page button is now **Start / Stop Inference Slot Machine**, and the
  cabinets' switches say **Inference Slot Machine** too (owner's naming). Stored settings are unchanged.
- **The backdrop is twice the size, in the same place.** 100% is 640 px tall (was 320 px), still top centre,
  still no more than 60% of the window or the chat column's width. **Small** is now 50%, the old size.
  Guards: `tests/inference_autoplay_harness.cjs` (twice at 100%, the old size at 50%) and
  `tests/overchat_slot_live.mjs` (a real browser: the copy fills its 60% share at 1280x800).
- **Windows: a save no longer fails while a poll is reading the file.** Windows refuses to swap a file
  in while another reader has it open ("Access is denied"), and the setup file and the wallet are
  read every few seconds without the write lock. Saves to both now retry the swap for a moment
  instead of losing the change (`shelf/filelock.replace`, `shelf/wallet._replace`); setup reads take the
  save lock. Found by Windows CI (`test_two_writers_cannot_lose_a_choice`). Guards:
  `tests/test_first_run.py`, `tests/test_bonus_on_win.py` (both fail on the old code).
- **The UI harness runs on a CRLF checkout.** A check counted a fixed 700 characters of the bundle and
  failed on Windows line endings; it now reads normalised text, and `tests/test_harness_crlf.py`
  runs the whole harness on a CRLF copy so Linux catches the next one.
- **Blackjack says who is dealing.** The felt only named a dealer when a machine seat was drawn
  as the opponent chip, and a table is created `white=human black=human` — so the state a person
  meets on a fresh table named nobody. One line under the DEALER label now always says it:
  `Dealer: Computer (instant)`, `Dealer: Hermes model <name> (thinks each turn)` (the name comes
  from Settings → Models → "Game Shelf opponent"), or `Dealer: Computer (house rules, instant)` for
  a table with no machine seat yet. `blackjack/game.py` sends `dealer_kind` / `dealer_line` /
  `dealer_note`; `desktop/src/30-game-page.js` (`dealerWords`) turns the seat plus the model name
  into the words, and `desktop/src/17-blackjack.js` draws them. Guard:
  `tests/test_blackjack_dealer.py`, and the `blackjackDealerContract` block in
  `tests/table_ui_harness.cjs`.
- **The built-in dealer is instant; only a model dealer thinks.** `_ai_dealer` handed the dealer's
  two quiet turns to any AI seat: the deal check (`phase "deal"`) and the play-out (`phase
  "dealer"`). Against the built-in computer the rules sat in `"deal"` until a second request ticked
  them over, and against a Hermes model **every hand cost two model calls**, one of them for a check
  the rules answer themselves. The deal is now checked inside the bet, the built-in dealer plays out
  inside the stand (a hand settles in 4–9 ms with no model call), and a Hermes-model dealer gets
  exactly **one** turn a hand with the felt saying "Hermes model is dealing…". `_defer_or_play` only
  defers for an `agent` seat. Guards: `tests/test_blackjack_dealer.py` (`test_the_built_in_dealer_*`,
  `test_a_model_dealer_gets_one_turn_per_hand`,
  `test_the_model_dealer_is_asked_once_per_hand_and_the_computer_never`).
- **Leaving blackjack, and sitting back down.** The start screen offers the three ways in by name —
  **Play vs computer dealer**, **Play vs my Hermes model dealer**, **Two players (same screen)** —
  and **Leave table** sits with them above the felt while seated (one obvious place: the row under
  the board is no longer drawn twice for a session table). Leaving between hands, with nothing on
  the felt, is one press and never says "forfeits"; leaving mid-hand asks once and says that hand's
  bet is lost.
- **Two players on one screen.** Blackjack now seats Player 1 and Player 2 against one dealer: both
  bet, both are dealt (Player 1, Player 2, dealer, twice), Player 1 plays every hand of their round,
  then Player 2, then the dealer once. Each hand settles to the person who staked it. Player 2's
  chips are a **table-only stack of 10,000** held in the table state, so a guest never spends or wins
  the Jackpot wallet's chips; the felt names both seats, marks the one on move, and says whose chips
  are whose. Hands carry a `player` seat, so old single-player saves load and play unchanged.
  `players=2` travels on the setup line (`allow-ai blackjack black=local players=2`) through a small
  generic `rules.setup(state, options)` hook in `kit.py`; `game.json` says `players: "1-2"`. Guards:
  `tests/test_blackjack_two_players.py` and `blackjackTwoPlayersContract` in
  `tests/table_ui_harness.cjs`.

- **One name for auto-spin.** The Jackpot cabinet's own switch said "Auto-spin" while the Games-page
  button said Inference Auto Play. Both now say **Inference Auto Play** (README and USAGE too); the
  stored setting is the same one. Guard: `tests/test_backdrop_wording.py`.
- **Inference Auto Play has a button, on the Games screen.** "Spin while Hermes thinks" was two
  settings in two places — the wallet's autoplay switch (`POST /jackpot/autoplay`) and the Jackpot
  backdrop switch (`jackpot2.overchat`) — and the shelf refuses a reply's spin while no machine reports
  itself visible, so either one alone looked like a feature that did nothing. The row beside the chips
  and points at the top of the Games page now carries one button: **Start Inference Auto Play** turns
  both on, **Stop Inference Auto Play** turns both off, and the on state is a filled red pill with an
  **On** word beside it. It is ON only while BOTH are on, because it reads the wallet and the store
  rather than remembering the last press: a switch flipped in the cabinet, the status bar or Settings
  moves the button with it. A refused request returns it to its real state and says why in one line.
  (`desktop/src/70-home.js`, `InferenceAutoPlayButton`.)
- **The copy over the chat is called a backdrop.** Every label a person reads says backdrop now —
  **Show as backdrop**, **Backdrop opacity**, **Backdrop size**, **Jackpot backdrop: …**, **Close
  backdrop** — and the cabinet's auto-spin switch reads **Inference Auto Play (spin when Hermes
  thinks)**. Only the words changed: every storage key (`jackpot2.overchat`, `jackpot2.alpha`,
  `jackpot2.size`, `gameshelf.slots.overchat`, `gameshelf.slots.overchat_alpha`,
  `gameshelf.slots.scale`), data attribute and contribution id is exactly what it was, so no stored
  choice needs a migration.
- **The backdrop may grow to 60% of the window.** The stage took 42% of the window and the machines
  were hard-capped at 320 px, which is why the size slider above 100% changed nothing on screen. The
  stage is 60% of the window now (720 px absolute ceiling), and 100% still draws exactly the copy it
  always did: the extra room is what the slider spends above 100%, and the fit stops at the room it was
  given rather than drawing past it and being clipped. **Small**, **Medium** and **Large** beside the
  size slider set 75%, 100% and 160% in one press. Still never wider than the chat column, still
  `pointer-events: none`, still see-through.
  (`desktop/src/78-overchat-slot.js`, `desktop/src/19-jackpot-overlay.js`.)
- **Tests.** `tests/inference_autoplay_harness.cjs` (run from the suite by
  `tests/test_inference_autoplay.py`) draws the real Games page from the built bundle, presses the
  button and reads the posts and the stored switch, proves a refused request leaves it honest, checks
  the button follows both switches, pins the stage's 600 px at a 1000 px window, that 100% is still the
  320 px copy, that 160% is taller, and that the three quick sizes write 0.75 / 1 / 1.6. The same
  module fails if any of the old over-chat wording comes back into `desktop/src`.

## 1.0.0 — in catalog review

First public release.

- **Eleven curated Play games:** Connect Four, Reversi, Checkers, Breakthrough, Gomoku, Chess, Go, Hex, Sea Battle, Blackjack and Slots. Each has seats, turns, a clear winner, a replay and a computer opponent.
- **A referee that says no.** Every move goes through the game's own rules engine, whether it comes from you, the built-in player or a model.
- **Your Hermes model as an opponent.** Give a seat to your own model. It gets the board and the legal moves and must answer with one legal move. Any provider works.
- **Play beside your work.** In Hermes Desktop, **Games** opens the graphical table, and a game can sit next to the chat while Hermes works.
- **Lessons and hints** on real positions, replayed through the game's own rules, so a lesson can never teach an illegal move.
- **Online play is optional and off by default.** One shared lobby with chat and play requests when you turn it on. Everything else works offline.
- **People play first.** A model calling the tool can never take a seat for someone. The other person joins with `/games <game> join`.

### After the 1.0.0 submission

The 1.0.0 entry pins commit `ccfe915` ([NousResearch/hermes-agent#154026](https://github.com/NousResearch/hermes-agent/pull/154026), tag `hackathon-submission`). 1.0.0 is the commit the catalog accepts; these changes came after it:

- **Four fixes for the catalog entry.** (1) The Doctrine "author a card" run is no longer a child process: the card is written through `ctx.llm.complete`, so there is no `hermes chat` invocation, no `--toolsets ""` (which Hermes reads as "not set") and no inherited approval-mode environment. (2) The see-through slot machines are a `composer.underside` slot contribution instead of a `position: fixed` div appended to the app's `<body>` with a stylesheet in its `<head>` and a scan of its textareas: the slot owns the place and the width, and nothing measures the app. (3) `HERMES_GAMESHELF_BOT_KEY` and `HERMES_GAMESHELF_STAFF_KEY` are declared in `config_schema` as `type: secret`, beside `lobby_key`. (4) The developer key and the egg-force file moved out of `~/.hermes` into the profile's plugin data folder, so one armed in a profile no longer armed another. (Both are gone entirely now — see **Second pass** below.)

### Second pass

A second pass over those fixes found four more. One was a blocker:

- **The lobby is wide enough to type in again.** On the Games screen the lobby column was `minmax(110px, 140px)`, which left its "say something" box about 20 letters wide. It is `minmax(220px, 280px)` again; the game cards keep their smaller tile minimum.
- **The over-chat machines really reach the top of the window in the Desktop.** The Desktop centres its composer dock with a CSS transform, and a transform traps a `position: fixed` child inside it, so the stage drawn from the composer slot always failed its placement check and fell back to the strip under the composer. The composer slot now keeps only the zero-height anchor it measures; the fixed stage is drawn from an invisible status-bar item (`overchat-stage`), which has no transformed ancestor. If the status bar is hidden or a host traps that too, the machines are drawn in the slot as before. The QA page now centres its composer dock with a transform like the Desktop does, and `tests/overchat_slot_live.mjs` fails on the old build there.
- **The over-chat machine measures itself when the switch is turned on later.** The strip that holds the two see-through machines attached its `ResizeObserver` in an effect with `[]` deps. The strip's element exists only while a switch is on, so a mount with both switches off ran the effect once against nothing, never attached, and never ran again: turning a machine on afterwards drew it at width 0 for ever, and the Jackpot v2 copy — which fits itself into that width — drew nothing at all. The effect now depends on the switch, and the width is read after the commit that puts the element in the tree. Proved in a real React render by `tests/overchat_slot_live.mjs` (driven from `tests/test_overchat_slot_live.py`), which opens the pane with both switches off, clicks the cabinet's own switch, resizes to 520 px and back, and turns it off again; with the old deps the same script fails exactly as reported.
- **Authoring a Doctrine card is signed, not attributed.** `doctrine author <name>` never ran that profile, yet the card and the notice said it wrote the card. The input is now a **signature**: one name, validated as a name, written into the card's `author` field, and every surface says "signed" instead of implying a profile ran. (Asking a profile to write the card would mean a cross-profile model call, which Hermes gates behind a trust setting this plugin does not ask for, and a child process is ruled out.)
- **A context with no LLM gets no model door.** `_complete()` returned a closure unconditionally, so on a surface without `ctx.llm` the AttributeError surfaced as "That profile did not answer." — advice about a profile that was never involved. It returns `None` now, and the caller says "needs one model".
- **The developer cheats are removed, not hidden.** `shelf/devgrant.py`, `scripts/dev-grant.py`, `scripts/dev-eggs.py`, the `/eggs` command, the forced-egg override, the `HERMES_GAMESHELF_EGG*` variables, `Wallet.grant()` and the key/force files are all gone, with `shelf/paths.py` (built only for those two files). The cheats were protected by a passphrase hash and a key file — native security against a copy of the source — and none of it is wanted any more. `tests/test_no_developer_cheats.py` keeps them from creeping back.

- **Tournament seats ask the right model.** A lambda in the champion loop captured the loop variable late; it now binds each entrant.
- **A flaky test is now deterministic.** The blackjack seating test dealt a random shoe; when a natural ended the hand early, the dealer's model was never asked to play, about one run in ten. It now deals a fixed hand.
- **The checkers strength test measures search, not the clock.** On a busy CI runner the clock-bounded expert could lose a seeded game; that test now runs the bot's deterministic node budget.
- **Corrected docs:** `SECURITY.md` lists all three hooks, and `LIMITS.md` counts eleven Play games.
- **The version chip tells a release from a development build.** A catalog install of the pinned commit, or a checkout at the release tag, reads `X.Y.Z`; any other build reads `X.Y.Z-dev`. `tools/release_check.py` and the release workflow keep the version, the changelog, the tag and the GitHub release in step.
- **Documentation:** a rebuilt README with a recorded demo and current Hermes Desktop screenshots, and a full docs set (usage, reference, architecture, configuration, troubleshooting, FAQ, development and testing).
- **Project files:** contributing guide, code of conduct, security policy, issue and pull request templates, and CODEOWNERS.

### Third pass

Three more fixes, and one sweep of the state files:

- **A state file with bad bytes is a fresh table, not a traceback.** `UnicodeDecodeError` is neither
  `OSError` nor `JSONDecodeError`, so an interrupted write or a UTF-16 save raised out of every
  command in the game. `kit.py` and the five shelf loaders now catch it as `ValueError`, which covers
  both a half-written file and bytes that are not text. `tests/test_corrupt_state.py` writes those
  bytes over every game's `state.json`.
- **A state file with the wrong shapes is repaired.** A `turn` that was a dict raised on every
  command and a `score` that was not an object raised in the picture, so one hand-edited or older
  file made a table unusable. `kit.load()` now puts the fields the shelf reads into their expected
  shape and leaves the game's own fields exactly as written.
- **The Hermes home is Hermes's answer.** `shelf/catalog.py` guessed `~/.hermes` when `HERMES_HOME`
  was unset, which is wrong for a profile, a container and Windows. It now asks
  `hermes_constants.get_hermes_home()`; with neither available the answer is no home rather than a
  path that may belong to another environment. `scripts/deploy.sh`, `scripts/verify-served.py` and
  `scripts/slot-audit.py` follow the same rule.
- **The network section names the arcade's one address.** A lobby server you host yourself reads a
  game's `HERMES-REMOVE.txt` from `raw.githubusercontent.com` when someone asks to remove their tile;
  the README's network bullet says so now, and `tests/test_catalog_review_guards.py` fails if any
  host the shipped code names is missing from it.

### Fourth pass

- **Blackjack deals a real Split.** Two cards of the same rank now offer **Split**: the rules
  (`blackjack/game.py`) put a second wager of the same size on the felt and deal one card to each
  hand, and the round keeps two or more hands, each with its own cards, wager, total and result.
  The hand being played comes first and is named on the felt; the dealer plays only once every hand
  is finished, and not at all when they all busted. Split aces take exactly one card each, and an
  ace with a ten after a split is 21 that pays even money, not a 3:2 blackjack. Pairs split on the
  same rank only (a king and a queen sit behind `SPLIT_EQUAL_VALUE`, off by default); resplitting
  aces is off (`RESPLIT_ACES`); double after a split is allowed, never on split aces; a round holds
  up to four hands (`MAX_HANDS`).
- **Double was already right, and stays right.** One card, then that hand stands, for twice its
  wager; it is offered on the first two cards only and needs the chips to match. The doubled hand
  now carries its original bet and total wager as separate numbers, so the felt can say
  "Original Bet: 1,000 | Total Wager: 2,000 (Doubled)" without either number becoming the next
  hand's bet.
- **The felt draws every hand.** `desktop/src/17-blackjack.js` draws each hand with its own wager
  and result, marks the one being played, offers **Split** as a move of its own (drawn disabled when
  the rules do not offer it) and states the round's net as the sum of its hands. `picture()` carries
  `player_hands`, `active_hand`, `total_wager` and `original_bet`; `legal()`, `parse()`, `bot()` and
  `explain()` know `split` too.
- **Older saves keep playing.** A `state.json` written before Split holds one hand in
  `state["hand"]`; `blackjack/game.py` lifts it into a hand record on read, so an interrupted
  session loads and settles exactly as before. `tests/test_blackjack_split.py` covers the round;
  `tests/table_ui_harness.cjs` fails on a build without the Split button.

## Development history (before 1.0.0)

The notes below were written during development, before the first public release.

- **Game Center loads on Windows.** A fresh Windows install answered every
  Game Center call with 404 "Plugin not found": `shelf/wallet.py` imported `fcntl`, which Windows does not
  have, so the backend never loaded. The wallet now takes the same one-byte `msvcrt` lock that
  `shelf/filelock.py` already uses there; Linux and macOS keep the identical `flock` path.
  `tests/test_windows_import.py` loads the dashboard API with `fcntl` blocked and moves chips through the
  Windows lock path.
- **Close Game Center sits top right**, level with the Games / Champions tabs, and
  floats top right on the other screens instead of the bottom-right corner. The lobby column's name and
  chat boxes take the full width with their button under them.
- **Game Center page lobby column is only the lobby.** The Lobby / Game tab
  row is gone: the Game tab was cut off at the column's edge and the page has no table of its own. A
  match the lobby makes shows as one card with **Play here** on top of the lobby; the name and chat rows
  wrap in the narrow column.
- **Sea Battle tells you when you sink their ship.** The computer fires back
  at once, so your sinking shot arrived with its reply miss behind it and the banner spoke only the
  newest shot. It now speaks the biggest news among the new shots: a sinking, then a hit, then a miss.
- **Backgammon is hidden for now.** It fails the game contract the other Play
  games pass (replayable dice, a Hermes model seat, lessons, ship-gate entry), so it is off Play and off
  every list: `backgammon/game.json` is renamed `game.json.future` (see `backgammon/HIDDEN.md`). Its code,
  the moving-pieces fix, the dice roll and the cover art stay for when it comes back.
- **Backgammon has a cover of its own.** Every Play tile draws its own
  board into the same 130 px stage, but Backgammon was the one game with no starting picture: its
  tile fell through to the dark stand-in scene an unknown id gets. `startingPicture('backgammon')`
  now hands back the standard opening position (the same one `backgammon/game.py` deals), and
  `coverArt` draws it with a new `backgammonCover()` — the table's own brown board, twenty-four
  points, the bar and the fifteen-plus-fifteen checkers, as a plain SVG with no controls and no
  clicks. The other games' tiles are untouched; a grid game still goes through `BoardSvg`.
- **One row of links out to the project on the Game Center main screen.**
  Under the header, beside **Experimental · Settings · Community creations**, sit three quiet links:
  **Report a problem** (the repository's new-issue page), **Contribute** (the repository) and **Add
  your own game** (`docs/SUBMIT-A-GAME.md` on GitHub). Each is the shared `textLink`, so a keyboard
  reaches it like any other control, and each click goes through the same `openInBrowser` door the
  Submit button and the community shelf already use — the address is handed to the person's own
  browser and nothing is ever framed or navigated inside Hermes.
- **The version chip is click-to-copy.** One press on the chip — or
  Enter/Space from the keyboard, the chip is now a real control with a tab stop — puts the full chip
  text (`v1.0.0-dev.N · YYYY-MM-DD · abcdef12`) on the clipboard through
  `navigator.clipboard.writeText`, with a hidden textarea and `execCommand('copy')` as the fallback
  where that door is missing. The chip wears **Copied** for 1.5 s and its tooltip ends with **Click
  to copy the version**, so a bug report can quote the exact build without anyone retyping it.
- **The side pane deals only against the opponent you name, and says who is thinking.** Four pane fixes landed in one pass. **Start over** is one
  door with a real pair of radios inside it — **( ) Computer** and **( ) Your Hermes model** — with
  *nothing* pre-selected: **Start** stays disabled until a choice is made, the strength row
  (Beginner … Expert) belongs to the Computer choice, the shared searchable **ModelPicker** belongs to the
  model choice, **Cancel** keeps the game exactly as it is, and the sentence above the radios names the
  pick ("…deals a new one against your Hermes model.") — it can no longer say "the computer" for a model
  game. A **strength press only sets the strength**: it never deals and never resigns, so no game starts
  from a difficulty button. The wait line under the board is now written once, for the pane and the full
  table alike: a Hermes model's seat reads **"Hermes is thinking… 12s"** the moment the board says it is
  that seat's turn (the model works outside the person's own request), the built-in player reads
  **"Computer is thinking… 12s"** only while a reply is actually in flight and **"Waiting for the
  computer… 12s"** otherwise, another person reads **"Waiting for <name>…"**, and the count starts at
  **0s** so a wait never looks frozen. The model is still named on the "You vs …" chip and on the wait
  line's hover. Four controls the pane cannot honour are **off the pane**, each behind a dated
  `FUTURE(2026-11-11)` note with its code kept in the bundle: the **bot ladder**, **Bots & leagues**
  (leagues, watching, passports, the open league), the **online-alert checkbox** (its system notification
  is a no-op) and the **Stock league "Read the design"** stub. `tests/table_ui_harness.cjs` pins each:
  radios unchecked with Start disabled, the Computer choice dealing a computer seat, the model choice
  dealing an agent seat, Cancel sending nothing, a strength press dealing nothing, the pane's clock
  ticking past 0s, and the four hidden items absent. The full page's own "Choose how to play" panel is
  untouched: it names its opponent and its strength on the controls that start a game, so it carries no
  silent default — reordering it (online first) is the next slice.

- **The over-chat copy can be placed and coloured.** The panel that already
  holds **Show over chat**, **See-through** and **Size** now carries two more rows. **Position** is a
  **Left-right** and an **Up-down** slider plus a **Centre** button: both are offsets from the place
  the copy has always had — centred over the chat column — so the default is byte-for-byte the geometry
  it had before these sliders existed (the offset of 0 hands the old answer straight back), and the
  travel is clamped so the whole machine stays inside the conversation and never lies over the
  composer. **Colour** is six swatches (the cabinet's own teal first, the default) plus a hue slider
  and a **Gradient** choice of four — teal (the current flat frost), violet→teal, sunset, mono — which
  tints the frost, the border and the glow of the frosted frame. The tint is one static rule scoped to
  the cabinet's root element inside our own stage, so **the reels and the symbol art keep their own
  colours**, and it never touches the cabinet's text shadow: the tint only rotates the frame's hue at
  the frost's own saturation and lightness, and `tests/jackpot2_look_harness.cjs` measures that the
  cabinet's ink keeps **7:1 or better (AAA)** against every frost at every hue — the worst case is
  7.9:1. A **Reset look** button puts see-through, size, position and colour back (the over-chat switch
  is not a look and is left alone). All seven settings (`.overchat`, `.alpha`, `.size`, `.posx`,
  `.posy`, `.hue`, `.gradient`) are written through `ctx.storage` and read live, so the copy follows a
  slider with no reload, in the cabinet's panel, both Settings views and the status bar's switch alike.
  Nothing of the mechanism this feature floats on was changed: not the chat-column finder, not the
  mount. `tests/jackpot2_harness.cjs` pins the default geometry against the pre-existing answer, the
  clamp at the edges, the composer rule, the six swatches and the gradient, and that the colour default
  is the teal the cabinet already draws, to the last digit.
- **The side pane is "Play while you code", and the way in is one you can see.** The right-hand pane and its command-palette command were named *Play while you
  wait*, and once × had taken the pane off the screen the only way back was Ctrl+K. Both now read
  **Play while you code** — the pane's own title, the strip's tooltip, the palette label and its
  keywords — while the internal ids (`id: 'pane'`, `hermes-gameshelf.wait`) are unchanged. Two
  doors now carry it: a button in the Game Center header beside the chips and points, and a
  status-bar item on the right wearing a small game icon and the same words while the pane is
  closed (it hides while the pane is open, and no version chip is added to the status bar). Both
  read one state, `paneOnScreen`, announced on the pane's own `gameshelf:pane-chrome` event — so
  ×, Minimize, the palette and the page handoff are followed at once — and both press the pane's
  own two functions: one press calls `openWaitPane()`, and while the pane is open the header
  button reads **Close side pane** and calls `closeWaitPane()`. New tests pin the rename, the two
  doors and the state they share (`tests/table_ui_harness.cjs`, `tests/test_play_pane.py`).
  `desktop/plugin.js` is built from `desktop/src/` with `tools/build_plugin.py`.
- **The Jackpot cabinet spins itself while Hermes works, says so, and shows what it pays.** *"auto-spin is NOT working"* was true, and the cause was not the hook path: the shelf
  spins on it — one spin for each inference reply, one for each tool call — only while a machine reports
  itself on screen, and the only surface that ever did was the ORIGINAL copy over the chat
  (`19-jackpot-overlay.js` posts `/jackpot/visible`). With Jackpot v2 up — the wait pane, the Games page,
  or its own over-chat copy, and the original copy off — nothing reported visibility, so
  `slotplay.autospin()` refused every hook and the reels sat still through a whole conversation.
  Visibility is now per SURFACE: `wallet.set_visible(on, source)` keeps a named flag for each (`slots`
  for the original copy, `jackpot2` for the cabinet), `visible` is true while any of them is drawn, and
  an older wallet file with one boolean still reads as the original copy's. Closing one surface can
  therefore no longer switch the automatic spin off while the other is still on screen. Nothing else
  about the feed changed — the same three hooks, the same `shelf/autobet.py` stake sizing, no idle timer
  — and the cabinet carries that sentence in full, with the same words as its tooltip. The
  **points** side is a choice now instead of an all-in press: a slider, a number and **Max** turn the
  slice the person picked into chips at the shelf's own rate (four points buy three chips, read off the
  payload's new `points_rate`, not a copy typed into the cabinet), a line under it says what spending the
  ranking costs, and a conversion is reported to `/api/balance` at once rather than at the next lobby
  poll. **What it pays** opens over the reels from the header: every combination and its payout at the
  bet on the table, jackpot row marked, generated from the live pay table the shelf is playing.
- **The win rate is drawn per session, and the return lands on target instead of over it.** Every machine now wins about half its spins — 0.50-0.52 of them pay at least the bet
  back — and returns its target rather than a number above it. Measured before the change: only 32.3% of
  a usual fruit9 session's spins gave the stake back (0.3484 with the machine's own strips, 0.3229 with
  the session's), and the solved returns were 1.1345 (fruit9) and 1.2231 (robot3) against a 1.10 target.
  The dilution is per reel now — one blank on every reel moves the hit rate about three points, wider
  than the two-point band the design calls for, so the coarse ladder is refined by a blank on ONE reel —
  and the paytable is solved for the largest everyday multiple whose jackpot still stands 25% above the
  best everyday pay, after which the jackpot is solved to add exactly the remainder, rounded up so a
  session is never a chip under its own promise. Every pay in both tables is at or above the stake the
  paylines share, which is what makes the published hit rate and *"pays at least the bet"* the same
  number; the dead `7` row on the fruit reels (a symbol no strip carries any more) is gone with it.
  Measured after: fruit9 0.5025-0.5069 with a return of 1.1001, robot3 0.5033 with 1.1000, both inside
  the band for every session seed sampled, with the everyday pays alone above 1.0 so a session that
  never hits the jackpot is still ahead. `tests/test_slot_win_rate.py` re-derives the hit rate from
  `reels.result()` spin by spin and holds both numbers to the spec; `.q-autospin-report.txt` carries the
  before/after table. The acceptance test is the exact enumeration, deliberately: a 200,000-spin sample
  pins the hit rate (0.5031 fruit9, 0.5025 robot3, both against 0.5025/0.5033 enumerated) but cannot
  resolve the return to a hundredth on robot3, where one 981-chip jackpot in a few thousand spins is
  ±0.005 of the return on its own.
- **The automatic spin is the hook path, pinned.** `tests/test_jackpot_autospin.py`
  drives the real `register()` hooks — the reply spins, the tool call spins, the turn spins, a shut
  machine spins nothing while the points still count, and a wallet under the smallest bet spins nothing
  and loses nothing — and proves the plugin schedules no work of its own, so time passing cannot spin.
  `tests/jackpot2_harness.cjs` pins the cabinet's side: it reports itself on screen under its own name,
  reports when it goes away, never posts a spin of its own, carries both lines, and opens the pay table
  from the live answer.
- **The lobby is everyone who is online, and find match is the games you picked.** Five things, one lobby. **(1) Everyone shows.** A signed-in person is in the roster from
  their first lobby connection — not because they queued, said hello or opened a page: the roster is the
  lobby socket (`presence.py`), and the Hermes connection is now kept up by *any* poll of the online side
  while online play is on, not only by the lobby page being open (`plugin_api._online_payload_unsafe`).
  The only way off the list is **Appear offline**, the first switch at the top of the lobby: it is saved
  per account (`availability.invisible`), the roster hides it from everyone but its owner, and requests to
  *or from* an appearing-offline person are refused with the same sentence a block gets — so the roster
  and the refusals never say which of the two is behind it. **(2) The request switches are per game.** One
  master switch plus one switch for each of the nine games the server can seat, labelled and tooltipped,
  reading the same `availability` the asks already used. **(3) Find match.** A row of chips — one game,
  several, or All games (the server's own `all`, so a game added later is covered) — and **nothing is
  picked for you**: the old button acted on whatever game happened to be selected, which is exactly how it
  came to say *"looking for blackjack"* when the person wanted Connect 4. Looking lives in a `looking`
  table, lasts until the person stops it (one tap) or is seated, survives a reconnect, and is dropped when
  someone leaves the lobby. A pass over it pairs two people who want the same game *right now* — someone
  else looking for it, or someone merely open to requests for it — and only when both are **online, visible
  and not already at a table** (`status() == 'online'`); a seated player is never invited anywhere and stays
  listed as *playing*. One offer per person at a time, and a pair that declined one is left alone for the
  ten minutes the direct-ask cooldown already used. The offer is one `play_requests` row with `offer = 1`,
  **either side may Join it or say Not now** (`_may_answer`), and Join runs the same private-unrated-table
  path a request takes. It reaches the person as a **dialog** ("X wants to play Connect 4 — Join / Not now")
  and as one dim grey line on the panel: the plugin has no non-context chat-line notice (the SDK offers
  toasts, silent OS notifications and model-addressed transcript directives, and nothing that writes a
  greyed line into the transcript that the model does not read), so the line is drawn by Game Center itself
  in the lobby's own notice area and never goes near the chat — **reported here as the fallback the ask
  names**. **(4) Half the width.** The lobby panel is `minmax(110px, 140px)` on the Games screen — half what
  it was — and the width it gives up buys one more column of game cards (`minmax(min(100%, 200px), 1fr)`).
  **(5) Posts are stamped and kept a day.** Every lobby post carries its date and time on both surfaces,
  nothing older than 24 hours is drawn, and the server's janitor **deletes** the old ones
  (`store.purge_lobby_posts`; the Hermes-local `lobby.json` drops undated and stale lines when it loads).
  The disclosure sentence now names appearing-offline and find-match among what the lobby socket carries.
  Tests: `tests/test_online_lobby2.py` (invisible, roster-from-the-socket, pairing by the chosen games,
  either side joining, no invite while playing, one offer at a time, the decline cooldown, seating clearing
  the pool, the janitor's sweep and find-match tidy-up, the hall kept up by any poll, and both UIs listing
  every seatable game) plus a new **lobby asks** section in `tests/table_ui_harness.cjs` (the offline switch
  and what it posts, one switch per game, chips that guess nothing, the offer dialog and its line, stamped
  posts and the 24-hour filter).

- **The original slot machine's copy over the chat comes back, and two machines can share one
  conversation (release blocker, 2026-11-11).** Owner's report: with **Show over chat** ticked nothing
  appears over the conversation, on either machine. Jackpot v2 was repaired in the entry below by
  restoring the mechanism that worked; this is the same repair for the *original* Slots, and the same
  class of cause. `SlotsOverChat` always mounted — the **show logic** was the defect: since 2026-11-10
  the copy was suppressed whenever a laid-out `.games-center-layout` was in the document, and Hermes
  keeps the Game Center page mounted *behind* the conversation, so the copy was hidden over the very
  screen it exists for (the same symptom as before: a faint copy that disappeared
  and did not come back). The show logic is 9433891's again, hardened: the route
  decides first — the Games page has a route of its own, `/games`, and now sits in the denylist — and the
  Games *page* is only trusted when the conversation is **not** on screen. A composer outside the games
  (a textarea that is in neither a play table, the wait pane, nor the Game Center page) *is* the
  conversation, so a Games page that is merely still mounted can no longer hide the copy from it, while
  a Games page holding the main area still gets no copy over it. The copy is also drawn without the
  `visibility: hidden` gate that waited for a measurement that may never arrive: the numbers are measured
  in the status item itself before the first paint (`useLayoutEffect` where the host has one, `useEffect`
  in the harnesses) with 9433891's chat-column rule — the first textarea's first ancestor wider than half
  the window, the window itself when the shell exposes no column — and every path that cannot measure
  looks again instead of leaving the copy out. The machine's look (the full cabinet with its points card
  and controls), the size slider, the opacity and the cabinet sizing are unchanged, and
  neither the odds window nor the status chip prints a win chance or a return on this machine either
  (the bundle-wide check in `tests/jackpot2_harness.cjs` pins that for both machines). **Both machines
  may now be on at once, and they share the conversation instead of covering each other**: the original
  keeps the **left half** of the chat column from its top-left corner, Jackpot v2 the **right half** from
  its bottom-right, each on its own switch (`gameshelf.slots.overchat` and `jackpot2.overchat`) — two
  copies that each stay inside their own half of the column cannot touch, whatever size they draw at.
  Harness: `tests/jackpot_overlay_harness.cjs` pins the mount with the switch on and no Games page, the
  "a mounted Games page does not hide it" regression, the route rule, the left/right halves, the
  no-overlap rule and that neither switch moves the other; `tests/jackpot2_fit.mjs` proves the same
  things in a real headless Chrome (both switches on, two real boxes, no intersection, the original on
  the left); `tests/slot_fit_regression.mjs` now asserts the copy is *drawn* over the conversation beside
  the pane instead of merely reporting it, and the QA pane page gained the real composer that check needs.

- **The Jackpot cabinet really floats over the conversation, and neither machine quotes odds any
  more (release blocker, 2026-11-11).** In real Hermes the v2 cabinet drew in *Play while you wait*
  and NOTHING appeared over the chat. The cause was a dependency: `Jackpot2StatusItem` took its
  geometry from `jp2LApply()`, which only measures after `jp2LEnsureLayer()` has created and appended
  a div to `document.body` — so on a host where that div cannot be created (or where only the status
  item's own tree renders) the copy was never drawn at all. The three independent analyses in
  `.q/overchat-why/` agree on the mechanism, and `desktop/src/19-jackpot2-layer.js` now does what the
  proven pre-rewrite machine did: it measures the frame itself (the chat column via the old
  `JP_chatColumn` method — first `textarea`, then the first ancestor wider than half the window; the
  right third of the window when there is no column, so the Hermes start screen works too) on mount, on
  window resize and on a `ResizeObserver` of the column, and draws the v2 stage as a `position:fixed`
  child of its own status span. No body node, no `createRoot` and no `createPortal` is needed; when a
  host react-dom *can* fill the layer div the machine is drawn there instead — one mounted machine
  either way, and all three host shapes are pinned by `tests/jackpot2_harness.cjs`. The copy is never
  zero-sized and never fully transparent (frame floored at 240×200, alpha floor raised to 0.25), and it
  says which frame it chose once on `console.info` as `[jackpot2] over chat: frame …` so the reason is
  visible without a debugger. A clear **Show over chat** switch with the size and see-through sliders now also sits inside
  the cabinet's own panel beside Auto-spin/Auto-bet and in Settings (the full screen and the
  play-while-you-wait pane, which is one component) — all of them, and the status-bar toggle, read and
  write the same `jackpot2.overchat` / `.alpha` / `.size` keys. Separately, **every win-chance and
  return percentage is off the screen of BOTH machines** (`18-slot-machine.js` and
  `18-jackpot2-machine.js`): no “53% win this session”, no “113.5% back promised this session”, no odds
  window percentages and no percentage beside a session mood. The mechanics are untouched — the shelf
  still draws and pays the same odds, and its own tests still pin them — and the picker still names a
  bonus or cold session in a word.

- **The version chip lives in Settings, and nowhere else.** It was one small chip too many in the
  status bar, so it became `GamesVersionChip` (`desktop/src/79-version.js`) and moved first to the Games
  header and the pane's foot; the rule is now — *everything* stays in the status
  bar except this chip, and the chip belongs to Settings. It is mounted exactly once, at the top of
  `SettingsPanel` (`desktop/src/60-settings-and-alerts.js`): the same `/v1/version` source, the same
  `v<version> · <date> · <8-char commit>` line (plus `· modified` on a dirty install), the same hover
  explanation and click-to-copy. Both Settings views are that one panel, so both carry it: the
  full-screen Settings screen (the header's own Settings link) and the play-while-you-wait pane, which
  gains a small gear in its header that opens the very same rows — no second copy of the switches, no
  new storage keys, and its way back labelled for the pane. The Games header's version row and the
  pane's version footer are gone; every other status-bar item (status, jackpot, jackpot2) is untouched.
  `tests/test_about_version.py` and `tests/table_ui_harness.cjs` pin the chip at the top of Settings in
  both views and its absence from the status bar, the header and the pane's foot.

- **Every table says who you are playing, and Blackjack can change opponent.** The seats the table already
  carries now name the other side on the playing surface itself: `opponentWords()` /
  `OpponentLine` in `desktop/src/30-game-page.js` read `seat.kind` and say **"vs Computer (Beginner)"**
  with the engine note in the tooltip, **"vs Hermes model: <model>"** when a model holds the seat, and
  **"vs Computer (the dealer)"** on a house table, where a strength would be a lie because the dealer
  plays the table's own rules. The chip sits above the board on the full page and in *Play while you
  wait*, and Blackjack draws the same line on its felt (`desktop/src/17-blackjack.js` takes `against`).
  A solo table that seats an AI side — Blackjack's dealer — now offers the same two ways on as every
  board game: **New game vs computer** (`allow-ai blackjack black=local level=…`) and **Play my Hermes
  model** (`allow-ai blackjack black=agent`). The side pane had no way to start a new Blackjack game at
  all; both surfaces now send `abandon` first when hands are already on the felt, because the table
  itself refuses a new setup over a session in play (two presses, never a surprise). Slots, which seats
  nobody, still offers one Play button. `tests/table_ui_harness.cjs` pins the words, the tooltip, the
  felt label and both button lines on both surfaces; `tests/test_blackjack_table.py` proves the same
  lines against the real table, including that a model seated as the dealer really plays its turns.

- **A move in the side pane lands when it is made.** The pane drew the board only from the read that
  followed the move, and that read came after the computer's whole search — so at Expert chess the
  person's own piece sat still for about two seconds. The pane now hands the move to `BoardSvg`'s own
  `pending` draw (`desktop/src/12-board-input.js`, `pendingCells`), paints the board from the command's
  own reply (`/command` already answers with `picture`), and skips the second `/board` read when the
  reply carries that board. Measured on this machine (load ~2): `GET /view` 73–86 ms, `GET /board`
  130–147 ms, a move line 75 ms (Connect Four, Normal) to 1.9 s (chess, Expert — the engine's own clock).
  `tests/test_move_latency.py` measures the phases and pins the two facts the redraw rests on, and the
  harness proves the move lands with no read behind it at all.

- **The table found online has its own chat, inside Hermes.** `shelf/online_table.py` keeps the last 50
  messages the socket carries — the `hello` frame opens with the list, every later `{"t":"chat"}` appends
  one — in the snapshot, and `say(text)` sends `{"t":"chat","text":…}` capped at the server's own 300
  characters; `POST /online/table/chat {text}` is the one door on the dashboard.
  `desktop/src/73-online-table.js` draws the table and `desktop/src/74-online-chat.js` the **Table chat**
  panel beside the board (under it in a narrow window): the
  server's own list with who said it and their role, a box, **Send**, and Enter, with the cap and the
  sharing said on hover. Nothing is drawn before the table's own feed has it, so the panel can no more
  invent a message than the board can invent a move; a message the server turns down — muted by the
  host, silenced, or too fast — arrives as a result no command is waiting on, is kept in the snapshot
  as `chat_error {text, sent, at}`, and the panel shows it in the server's own words and puts the
  refused words back in the box, so nothing typed in the dock is ever swallowed. `tests/test_online_table.py`
  chats both ways through a real in-process server
  and pins the last-50 trim, the 300-character cap, the exact frame and the server's own refusal — as
  does a fake socket without a server in the way for the frame; `tests/table_ui_harness.cjs` pins the
  panel, the one route, Enter, the refusal shown once from the feed, and the empty box. Both are
  mutation-checked (dropping the trim, the cap, the frame name, the hello list, the Enter handler, the
  refusal branch or its surface fails them).

- **The slot cabinet fits the page it is given.** Inside Game Center the machine keeps one drawn width
  (1183 px) and scales down to fit, with a 45% floor on the height term and a 20% hard bound so a short
  or hidden page never renders an invisible machine; the width term still wins on narrow pages so nothing
  is clipped sideways, and the fit re-runs when the person switches machines. `tests/slot_fit_regression.mjs`
  proves it in headless Chrome at eight window sizes, including a machine switch, and is mutation-tested:
  restoring the old `width: 100%` wrapper or a zero floor makes it fail.
- **The odds panel quotes the window the session actually drew.** `slotplay.odds()["range"]` published the
  usual 50–55% whatever the draw was, so a bonus (60%) or cold (40%) session showed a promise contradicted
  by the number beside it. It now publishes `reels.chance_window()`. The four tests that assumed a usual
  draw — and read `shelf.reels`, a second module copy with its own seed — now read `slotplay.reels`; a run
  that failed about one time in five is stable across 20 identical runs, and `tests/test_session_draws.py`
  forces bonus, cold and usual draws by seed instead of waiting for luck.

- **The build states its own identity.** `dashboard/version_stamp.py` (vendored from the suite
  template) resolves `BUILD_INFO.json` → live `git` → `plugin.yaml`; `GET /v1/version` reports
  version, commit, commit date, install time, dirty state and channel, and `GET /about` returns the
  same data from the same function.
- The version chip reads `v1.0.0-dev.N · 2026-11-09 · 19f7a2c`, turns amber and says `modified` when the
  installed copy came from a dirty tree, and copies the line on click for a bug report. It fetches the
  route rather than carrying a number in the bundle, and it is drawn at the top of Settings, never in the
  status bar (see 1.0.0, above).
- `scripts/deploy.sh` rebuilds the bundle, installs, stamps and ends in `scripts/verify-served.py`,
  which fails when what Hermes will run is not this tree.
- `tests/test_about_version.py` covers the contract: the stamp is vendored, never invents a commit,
  `BUILD_INFO.json` is gitignored, the bundle carries the badge, and both routes agree with the
  manifest.
- **A failed fallback is a logged failure, not a silent one.** Seventeen `except …: pass` blocks and
  empty `catch` blocks across the shelf, the dashboard and the table games now write a warning with
  the traceback instead of discarding it — the engine quit, board read-back, dossier note, lobby
  socket close, lock and temp-file cleanup, thumbnail build, key-file permissions, state save and the
  spin log. Behaviour is unchanged: every one of them still falls back rather than raising.
- **The spin log reports its own failures.** `shelf/spinlog.py` keeps one JSON line per spin so a
  payout can be re-derived rather than argued about; a log that could not be written (or a
  rollover that could not happen) now says so at warning level. `tests/test_regression_spinlog_logging.py`
  pins both, and the healthy path stays silent.
- **`online/store.py`'s standalone import path works.** It imported `league`, which it never used,
  and never imported `guard`, which it calls — `guard.skeleton()` raised `NameError` on that path.
  `tests/test_regression_store_fallback.py` fails on the old code.
- Dead code removed where the scanner had proof nothing used it: an unused `importlib` import in
  mafia, a team-dice read whose value the total already supplies, a game-state read in `reveal`, an
  empty dict in setup that was never merged, and numeric regex flags on an f-string with no
  placeholders. Gomoku's greedy level now takes an argmax instead of sorting.
- **The scanner config says what it skips, and why.** `.aislop/config.yml` names every exclusion
  (generated bundle, developer harness, recorded evidence) and silences exactly four cross-part
  JavaScript rules inside `desktop/src`, where parts are concatenated by the build. Coverage goes up,
  not down: 192 → 236 files, and `.aislop/ci-baseline.json` makes CI fail on new findings only.
- **A table found online can be played in Hermes.** `desktop/src/73-online-table.js` draws the lobby
  server's own per-seat picture with the same `BoardSvg` the local table uses, reads `GET
  /online/table` every 400 ms and sends every click as `POST /online/table/cmd {action:'move',args}` —
  there is no local game behind it, so it can never post a local move, and the turn line uses the product's
  wording (*Your turn* / *Waiting for …* / *Reconnecting…*), never a claimed model. **Play here** on a
  matched table (dock and lobby column) opens the room in Hermes with `POST /online/table/open`, the
  browser stays as a small secondary link, resign asks once, and **Close table** posts
  `/online/table/close` without ending the match. `tests/table_ui_harness.cjs` pins the online turn
  line, the command route, the locked board while a move is out, and that the local agent seat still
  says it is thinking.
