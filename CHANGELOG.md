# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/), and this project adheres to
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Fixed

- On devices with two outputs, names, rooms and types could be attached to the
  wrong output, so switching one operated the other. The output number now comes
  from the site's `outputSettings` rather than the order of `devices[]`.
  Affected installs will see names move between the two entities of such a
  device after the site is next refreshed.

## [0.18.1] - 2026-12-17

A maintenance release with no change in behaviour. It clears the repository's
security advisory for the dashboard's build tool.

### Security

- The dashboard is built with Vite 8.4.4, which fixes GHSA-p4f5-76q4-ffq7
  (#191). The advisory is about Vite's development server, so installs were
  never affected: Home Assistant loads the prebuilt `www/panel.js`, which is
  unchanged.

### Changed

- Development tooling updated: ruff 0.17.7 and cryptography 51.0.1 in
  `uv.lock` (#187), Dependabot now keeps `uv.lock` up to date (#188), and the
  CodeQL action 4.39.7 (#190).

## [0.18.0] - 2026-12-14

### Added

- TRM-01 thermostats get a **Floor temperature** and a **Room temperature**
  sensor (0.1 °C). The thermostat only sends these when asked, so both are
  read every 5 minutes in the background (0x045B, sensor 0 = floor, 1 =
  room), a second apart, and read again if a thermostat doesn't answer. Each
  sensor appears after its first reading, so a thermostat without a floor
  sensor doesn't get one stuck at unknown. A reading older than 15 minutes
  shows as unavailable instead of an old value, and a thermostat that misses
  three polls in a row is logged as a warning (#184, by @joshuashire).

### Changed

- The services that change the Plejd site (`add_device`, `remove_device`,
  `move_device_to_room`, `update_room`, `remove_room`, the scene services and
  the schedule services) can only be called by Home Assistant administrators,
  like the dashboard and its websocket commands. `all_off` and
  `scan_new_devices` stay open to every user (#183, by @joshuashire).

## [0.17.0] - 2026-12-06

### Fixed

- Thermostats set their temperature unit the way Home Assistant 2026.11 and
  later expect, so the deprecation warning in the log is gone. The old way
  stops working in Home Assistant 2027.11. Older versions still work.
- Syncing areas with Plejd rooms now also moves wall switches and remotes that
  only have buttons, not just lights, relays and motion sensors. Their room is
  read from the Plejd site, and existing installs pick it up on the first
  health poll after the update (#141).

## [0.16.0] - 2026-12-05

### Changed

- **Breaking:** thermostat presets use Home Assistant's standard names, so they
  get translated labels and icons: `none` is now `home`, `vacation` is `away`,
  `night` is `sleep` and `day` is `eco`. `boost` and `frost` are unchanged.
  Update automations, scripts and conditions that use the old names (#157, by
  @audun-v).

### Added

- Thermostats can be turned off. The climate entity has the HVAC mode Off, and
  `climate.turn_on` and `climate.turn_off` work. Choosing a preset while the
  thermostat is off turns heating back on (#157, by @audun-v).

### Fixed

- TRM-01 thermostats now show their real target temperature, room
  temperature, preset and whether they are heating. The values are read from
  the state reports Plejd already sends, so there is no extra polling. Before,
  the target was a fixed 21 °C placeholder and the room temperature was empty.
  Min and max come from the thermostat's limits in the Plejd app, and the step
  is 1 °C because the thermostat reports whole degrees (#156, by @audun-v).

## [0.15.0] - 2026-12-05

### Changed

- Area sync now also moves WMS-01 motion sensors to the Home Assistant area that
  matches their Plejd room, like lights and relays already are. Input-only
  devices (remotes without an output) are still not synced (#141).
- The Plejd dashboard has a new look, shared with the other Villa panels. A
  green hero at the top says how many lights are on right now and in which
  rooms, with lights on, rooms lit and scenes as small tiles. Chips show
  whether Plejd is connected through the gateway or Bluetooth and whether a
  device needs attention, and a button turns everything off. The tabs are pill
  navigation in the hero, and on the other tabs the hero shrinks to the
  headline. The dashboard has its own light and dark theme, which follows Home
  Assistant by default and can be switched with the sun/moon button or under
  Settings. On a phone the tabs get their own row, and a menu button opens the
  Home Assistant sidebar.
- The dashboard's long explanations sit behind a small ⓘ next to each
  heading. It shows on hover or keyboard focus, and a tap opens it on a phone.
  Below 600 px every form shows one field per row, so the time and fade fields
  no longer overlap or stick out of their card on a phone. The lamp lists are
  one column with full names, and sections are spaced evenly. Checkboxes and
  time fields follow the dashboard's own theme, not Home Assistant's.
- Buttons, switches and sliders keep their distance from each other. On a touch
  screen every tap target is at least 40–44 px, and the sliders look the same in
  every browser, with a filled track and a round handle. On a phone a room's
  brightness slider and switch get a row of their own, and lamp names wrap over
  two lines instead of being cut off.

### Fixed

- A gateway socket that drops while the keep-alive ping is sent no longer logs a
  warning with a full traceback. It is logged as a short info line and the
  gateway reconnects as before.
- Short internet outages no longer flip every Plejd entity to `unavailable` for a
  second or two (which polluted history and triggered automations). When the
  gateway or BLE link drops, entities now stay available for 30 s while the
  integration reconnects, and only go unavailable (with one warning in the log)
  if nothing reconnects in that time. Commands sent during the gap still fail
  with an error. Each drop is logged at info level with the transport and, for
  the gateway, the websocket close code.

## [0.14.3] - 2026-11-22

### Fixed

- Turning a Plejd light or room off from Home Assistant no longer makes it
  forget its brightness. Every off was sent as on/off + level 0, which the
  dimmer stored, so the next on from a wall switch, remote or the Plejd app
  came back at minimum brightness. Off is now the same state-only command the
  Plejd app and wall switches send, so the light comes back at its previous
  level wherever it is turned on (#166). This covers single lights, rooms and
  `plejd.all_off`. A light that already has level 0 stored comes back dim once
  more; dim it up once and it keeps its level from then on.
- The activity log no longer credits an off from Home Assistant to the Plejd
  app or the light's own switch when it runs through a gateway (#166).

## [0.14.2] - 2026-11-14

A maintenance release with no change in behaviour. It clears the repository's
security advisories for development dependencies.

### Security

- The development and test dependencies flagged by security advisories are on
  fixed versions: aiohttp 3.14.5 and multidict 7.2.1 (#162). Installs were never
  affected, because at runtime the integration uses Home Assistant's own aiohttp.

### Changed

- Development tooling updated: pytest 9.2.0, pytest-asyncio 1.5.0, ruff 0.17.5,
  bleak 3.1.0 (#162, #163) and the CodeQL action 4.39.3 (#160).

## [0.14.1] - 2026-10-11

### Added

- The Automations tab has a read-only **In the Plejd app** card listing schedules
  made in the Plejd app (sunrise/sunset schedules with their scene, days, offsets
  and night reduction), read live from the Plejd cloud. Diagnostics now include
  `site_structure`, the site's cloud data reduced to keys and value types only, with
  no values (#150).

### Fixed

- Plejd could stay unavailable until Home Assistant was restarted. This happened when
  the gateway connection dropped again while a reconnect was finishing. The reconnect
  now keeps retrying until it is really connected, and a drop during a running
  reconnect is handled by that same reconnect, so unloading the integration stops it
  cleanly (#151).

## [0.14.0] - 2026-10-10

A **Log** tab on the dashboard: every light, switch and alarm change for the last
30 days with where it came from, plus **Night watch** notifications for lights that
go on at night.

### Added

- **Log** tab on the dashboard: lights switched on or off or dimmed, and alarm-panel
  changes, with their Plejd room and their source: a person, automation (with its
  trigger) or script in Home Assistant; a whole-room command (the Plejd app); a
  Plejd remote or wall switch, motion sensor, scene or on-device schedule; or
  "outside Home Assistant". A dim is one entry from start to end level (it ends when
  the level has been still for 3 s). Alarm changes name who changed them when the
  alarm integration reports it (e.g. Verisure's `changed_by`). Kept for 30 days.
  Search, filters (type, source, room, period, time-of-day window) and "load earlier".
- **Night watch:** a notification (phones via notify services, and/or in Home
  Assistant) when a light goes on inside a night window; automations, scripts and
  Plejd schedules are skipped by default, alarm changes can be included.

### Fixed

- A scene run is credited only to the lights that belong to that scene (from the
  site's scene steps), so a light switched by hand at the same moment isn't logged
  as the scene (#148). Membership counts as unknown, and the scene stays a candidate,
  while the app hasn't synced a scene edit to the mesh.
- WMS-01 motion sensors are named by their Plejd title instead of "Motion sensor".

## [0.13.0] - 2026-10-10

A new dashboard: React-based, translated into English and the Nordic languages,
with room cards and an edit mode. Device areas can now follow Plejd rooms.

### Added

- The dashboard speaks English, Svenska, Norsk, Dansk, Suomi and Íslenska. It follows
  your Home Assistant language by default; **Settings → Language** overrides it for
  this browser.
- **Edit** above the room cards: rename rooms and lights, pick lamp types, reorder
  the cards (drag, or ◀ ▶ on touch screens) and size them S/M/L, then **Save** or
  **Cancel**. Room and light renames go to Plejd too (`plejd.update_room`, and the
  device rename mirror). Card order and sizes are stored in Home Assistant, so every
  browser shows the same layout.
- Five more lamp types: downlight, chandelier, outdoor lantern, ground light and
  post light.
- **Sync areas with Plejd rooms** (Settings tab, off by default). When on, each device
  is moved to the Home Assistant area matching its room in the Plejd app, and follows
  it when it is moved to another room later (picked up by the daily cloud sync). A room
  matches an area by name, alias or part of the name ("Vardagsrum / Allrum" matches
  "Vardagsrum"); rooms without a matching area are left alone until one is created
  or renamed to match. Turning it on aligns every matching device; an area picked by
  hand afterwards sticks until the device's Plejd room changes again.

### Changed

- The dashboard is rebuilt in React + Vite (`frontend/`, built to `www/panel.js`) and
  split into **Devices**, **Automations** and **Settings** tabs.
- Setup moved from the integration's **Configure** dialog into the dashboard's
  **Settings** tab: holiday mode, the gateway/Bluetooth communication choice and the
  **Add a device** wizard. Schedules are managed on the **Automations** tab. The
  **Configure** dialog now only shows or hides the dashboard.
- Lights on the dashboard are grouped into one card per Plejd room. The card's switch
  and slider drive the room's own group light (one mesh command, like the app); each
  light is a tile drawn as a 3D lamp (three.js) that lights up with its brightness.
  Pick each light's lamp type (bulb, pendant, spotlight, ceiling, LED strip, table,
  floor, wall) with the ✎ button; it is saved in Home Assistant.

## [0.12.0] - 2026-07-25

Manage much of your Plejd site from Home Assistant: rooms, scenes, schedules
and device placement are now editable from services, and the site keeps itself
in sync automatically.

**One caveat worth reading first:** creating or editing a scene or a cloud
schedule writes to the Plejd cloud only. The physical mesh is programmed by the
Plejd app, so open the app once (while it can reach your devices) before relying
on a new or changed scene/schedule running locally.

### Added
- **Automatic cloud sync.** Every 24 hours the integration checks the Plejd cloud
  for site changes (devices/rooms/scenes added or renamed via the Plejd app,
  gateway added) and reloads automatically if anything differs — no manual
  Reconfigure needed, though Reconfigure still works for an immediate sync.
- **Scene management (`plejd.create_scene` / `update_scene` / `remove_scene`).**
  Scenes were previously execute-only; they can now be created, edited and
  deleted from Home Assistant, including per-output steps (on/off, level, colour
  temperature, cover tilt, climate boost) and whether the scene is hidden from
  the app's scene list. Cloud-only — see the caveat above about opening the
  Plejd app once so the mesh is programmed.
- **Room management (`plejd.update_room` / `remove_room`).** Rename a room,
  change its display order, or recategorise it (Kitchen, Bedroom, …), and delete
  rooms that no longer hold any devices — the delete is refused rather than
  orphaning devices if the room still has some.
- **Move a device between rooms (`plejd.move_device_to_room`).** Reassign a
  device without the Plejd app. Single-output devices only for now: a capture
  confirmed the outputs of a multi-output device can sit in different rooms, but
  the mesh command targets the device's shared address and it is not yet
  confirmed how it distinguishes between outputs — so rather than risk moving
  the wrong output (or both), those devices are refused.
- **Remove a device (`plejd.remove_device`).** Decommission a device from the
  site and drop its Home Assistant entities in one call.
- **Cloud schedules (`plejd.create_schedule` / `update_schedule` /
  `remove_schedule`).** The app's astro schedules — run a scene between two
  sun-relative events (sunrise/sunset ± offset), optionally limited to chosen
  weekdays, with an optional night-reduction window that applies a second scene
  overnight. Two limits worth knowing: `update_schedule` and `remove_schedule`
  can only target schedules created through this integration, not ones you
  already made in the Plejd app (reading those back from the cloud is not
  decoded yet), and only sun-relative triggers are supported — fixed
  clock-time schedules are not. Distinct from the existing on-device weekly
  time→scene schedules, which remain available.
- **Room category when commissioning.** `plejd.add_device` accepts a
  `room_category` so a room created during commissioning is filed correctly
  straight away.
- **Bound-device classification.** Devices bound as dim remotes are now
  classified as door/window sensor, motion sensor or button remote, and the
  dashboard's binding editor adapts its controls to the device kind rather than
  offering button-remote options for everything.
- **Repair notice when the cloud returns unusable data.** If the daily sync is
  skipped because the Plejd cloud served a truncated or malformed site, Home
  Assistant now raises a repair issue explaining that nothing was removed and
  the last good copy is still in use — previously this was silent, so a site
  that had stopped syncing looked identical to one that simply had not changed.
  It clears itself as soon as a usable response arrives.

### Fixed
- **Concurrent management operations could overwrite each other.** Every
  operation that edits the site (scene/room/schedule/device services, adding a
  device, the dashboard's schedule editor) now builds its config-entry payload
  while holding the reload lock rather than before waiting for it, so two
  operations running together no longer discard one another's changes. Two
  schedule additions arriving at once could previously be handed the same
  schedule slot and id.
- **Duplicate and missed reloads.** The reload guard is now a real per-entry
  lock rather than a shared flag any operation could clear out from under
  another, and a reload that a concurrent change still needs is no longer
  dropped when a follow-up attempt fails.
- **Commissioning a device could reload the entry twice**, racing itself.
- **A malformed `inputAddress` entry from the cloud aborted site parsing**,
  taking every other device with it; the bad entry is now skipped.
- **Truncated cloud responses could silently wipe entities.** A site response
  missing whole collections, carrying wrong-typed fields, or listing a device
  that resolves to no mesh address or hardware record is now rejected instead of
  cached over the working copy — previously it could remove every device, scene
  or room entity of the affected kind until a later poll restored them.
- **A transient cloud failure could prompt for your password.** Only Plejd's own
  credential-rejection response starts reauthentication now; timeouts, rate
  limiting, gateway errors and malformed replies are treated as retryable.
- **Repeated cloud logins while the mesh was out of range.** A site whose devices
  are unreachable at startup no longer re-attempts a cloud self-heal on every
  Home Assistant setup retry.

### Changed
- Setup and Reconfigure refuse a malformed site response rather than storing it,
  reporting it the same way an unreachable cloud is reported.

### Docs
- Folded the 2026-07-21 gateway protocol live capture findings into
  `docs/gateway_protocol.md` (ping/pong cadence and message shapes).

## [0.11.0] - 2026-07-20

### Added
- **Interactive light control on the Plejd dashboard.** The panel's Lights list
  gained the two controls the real Plejd app has: tap a light's name to toggle
  it, or drag a brightness slider (shown only for dimmable lights) to set its
  level — the command ships once, on release, not on every drag tick, so
  dragging can't flood the mesh. Rapid repeated taps/drags are handled
  correctly even faster than the round-trip to the backend.
- **Device-health summary widget on the Plejd dashboard.** A new panel section
  surfaces any faulted device (overtemperature, overcurrent, …) at a glance —
  "All devices healthy", or one row per faulted device naming it and its
  active fault flag(s) — without leaving the panel to dig through Settings.
- **Site-wide all-off (`plejd.all_off`).** A new service — and a matching
  `button.plejd_all_off` ("All lights off") entity usable straight from HA's
  UI — turns off every Plejd light output in the site in one call, mirroring
  the Plejd app's prominent all-off master control.
- **Scenes on the Plejd dashboard.** A new panel section lists every Plejd
  scene with an **Activate** button, calling the standard `scene.turn_on`
  service.
- **Schedule editor on the Plejd dashboard.** The existing on-device weekly
  time→scene schedules (previously only reachable via the integration's
  config-flow "Configure → Schedules" dialog) can now be listed, added, and
  deleted directly from the panel.
- **Motion & illuminance status on the Plejd dashboard.** A read-only panel
  section lists every WMS-01 motion sensor with its current state ("Detected" /
  "Clear") and paired illuminance reading in lux, grouped per physical device.
- **Climate (TRM thermostats) on the Plejd dashboard.** A new panel section
  lists every Plejd thermostat with its current temperature and `+`/`−` step
  buttons for the target temperature, calling `climate.set_temperature`
  directly — step size and min/max come from the entity's own attributes.
- **Covers on the Plejd dashboard.** The panel now lists every Plejd cover
  (JAL/MTR blind) alongside the lights, with **Open / Close / Stop** buttons
  calling the standard `cover.open_cover` / `cover.close_cover` /
  `cover.stop_cover` services. A cover that supports setting an exact position
  also gets a slider that sends `cover.set_cover_position` only on release,
  not on every drag tick, to avoid flooding the mesh.
- **Holiday mode (presence simulation).** The Home Assistant equivalent of the
  Plejd app's "Semesterläge": a **Holiday mode** switch that, while on and within
  a configurable active time-of-day window (default 18:00-23:00, may cross
  midnight), periodically turns a random subset of lights on for a randomized
  duration to make the home look occupied while away. Targets a configurable list
  of lights, or every Plejd light if none are picked — drives plain
  `light.turn_on`/`light.turn_off`, so any Home Assistant light works, not only
  Plejd's. Configure target lights and the active window from **Settings →
  Devices & Services → Plejd → Configure → Holiday mode**.
- **Remote button profiles (backend).** Groups a device's raw HA device triggers
  into friendly, per-button "profiles" for the (upcoming) dashboard button-press
  editor: a fully generic grouping/humanizing fallback works for any remote from
  any manufacturer with any number of buttons (groups by trigger `subtype` when
  present, humanizes raw type/subtype strings); a handful of built-in profiles
  (IKEA TRADFRI on/off switch, STYRBAR, RODRET; Philips Hue dimmer switch and Tap
  dial switch; Aqara/Xiaomi WXKG and Opple switches; SONOFF SNZB-01) give nicer
  named buttons for common remotes on the standard Zigbee2MQTT action convention;
  and a Store-backed custom-override manager lets an admin define/replace a
  device's button profile via WebSocket, effective immediately with no release
  needed. The existing `plejd/device_triggers` WebSocket command now also returns
  a `buttons` key (grouped view, custom override > built-in profile > generic)
  alongside the unchanged `triggers` key. Backend-only; frontend consumption is a
  follow-up.
- **Remote bindings: any trigger → any action.** Beyond hold-to-dim, a binding
  can now map *any* remote trigger (any button, short/long press, hold,
  release, click, …) to an instantaneous action on its target: **toggle**,
  **turn on**, **turn off**, **activate a scene**, or **call any service**
  (an escape hatch that merges the target in). Stored as a `presses` list on the
  binding and validated before saving. The dashboard editor's "Add a binding"
  form gained a **Press actions** section: add any number of trigger → action
  rows (reusing the same remote's device triggers as the dim up/down/release
  pickers), with conditional fields per action type and client-side validation
  before saving. The bindings list also now shows a "N press action(s)"
  summary alongside each binding's up/down/stop.
- **Whole-room lights (responsive, one command).** Each Plejd room is now exposed
  as a group light that switches/dims the entire room in a **single** `0x0098`
  mesh command to the room's group address — the way the Plejd app controls a
  room — instead of Home Assistant fanning an area out to one command per output
  (which lagged, especially over the gateway). Built from the cloud site's
  `roomAddress` + `outputGroups`; room state is aggregated from its member outputs.

## [0.10.0] - 2026-07-19

### Added
- **Remote → light dim bindings (backend).** The integration can store "hold a
  remote to dim a light/room" bindings and attach any remote's HA **device
  triggers** (IKEA, Hue, ZHA, Zigbee2MQTT — any trigger) to a smooth
  brightness-step ramp. Targets **any** Home Assistant light or a whole **area**,
  not only Plejd. A binding on a single **Plejd** light rides Plejd's native ramp
  over the site's chosen transport (gateway or BLE, per the transport option);
  everything else uses the generic ramp. Managed over a WebSocket API and
  configured from the Plejd dashboard editor (see the dashboard entry below) (#76).
- **Plejd dashboard (sidebar panel).** A custom Plejd panel in the Home Assistant
  sidebar — its own web code, not a Lovelace view. It lists the site's Plejd lights
  and hosts the **remote dim-binding editor**: pick a light or a whole room, pick a
  dimmer remote, and map its hold/release **device triggers** (dim up / dim down /
  release) — no YAML. Show or hide the panel in the left navbar via **Settings →
  Devices & Services → Plejd → Configure → Show or hide the dashboard** (#76).
- **Remote hold-to-dim (`plejd.start_dim` / `plejd.stop_dim`).** Bind a dimmer
  remote's "move while held / stop on release" actions (IKEA/Hue style) to these
  services and the light ramps smoothly over the gateway — reliable since the ack
  fix — instead of the chunky `input_number` + `repeat` workaround. Targets any
  Plejd light, or a whole **area** ("a Plejd room") to dim every dimmable light in
  it together in one gesture (#76).
- **Add a device, from Home Assistant.** A new `plejd.add_device` service
  commissions an unprovisioned Plejd device into the mesh directly from HA — cloud
  registration, Diffie-Hellman key exchange, mesh access address, and node index —
  no Plejd app needed. `plejd.scan_new_devices` finds candidates over Bluetooth.
  Both are also wrapped in a guided **Add a device** wizard under the integration's
  **Configure** menu (Settings → Devices & Services → Plejd → Configure), which
  lives on the integration entry itself rather than any specific device, so it
  works the same with or without a gateway.
- **Dimmer start level.** A per-output *Start brightness* number — the level a dimmer jumps to when first switched on (`SetOutputStartLevel`, opcode `0x00CF`; same level encoding as min/max).
- **Device health sensors.** A per-device *Fault* binary_sensor (diagnostic, `problem` class) surfaces the device's `NotifyEvents` flags (overcurrent, overtemperature, overload, …); polled every 10 min, replies on LastChanged. Validated against healthy hardware (clean bitfield → no fault).
- **Dimmer transition time.** A per-output *Transition time* config number (seconds)
  controls how fast a dimmer fades (`SetOutputSpeed`, opcode `0x00CB`). Validated on
  real hardware (an 8-second fade-in was observed). Joins the existing min/max
  brightness, dimming-curve, and phase-edge dimmer settings.
- **Remote gateway transport.** When the site has a Plejd Gateway (GWY-01),
  control runs over Plejd's cloud WebSocket (`wss://ws-ie.api.plejd.cloud`) so it
  works even when Home Assistant is out of Bluetooth range. The coordinator picks
  a transport gateway-first with automatic **fallback to Bluetooth**. State is
  push-based on both paths — the gateway pushes via `mesh.out`, Bluetooth via
  LastChanged broadcasts. Validated end-to-end on real hardware (command relayed
  through the cloud, state pushed back).

### Fixed
- **Reconnect loop could die silently and never recover.** The background
  reconnect task only caught `ConfigEntryNotReady`; any other failure (e.g. a
  cloud auth rejection while trying the gateway) escaped uncaught, killing the
  loop permanently with no retry and no reauth prompt — every light stayed
  `unavailable` until Home Assistant itself was restarted. Auth failures now
  start reauth and stop; every other failure is retried with backoff instead of
  silently ending the loop.
- **Every output past the first on a multi-output device (e.g. `DIM-02-LC2`)
  silently ignored commands.** `async_set_output` sent `0x00C8`
  (`OUTPUT_STATE_AND_LEVEL`) using the per-output cloud address with an
  `output` byte in the payload — but `0x00C8`'s own decode semantics treat
  `output` as a device-level channel selector (`output=cmd.data[0]`), not the
  per-output address. That only happened to work for output 0, where the
  per-output address coincides with the device's base address. Confirmed on a
  live gateway capture that the app always sends `0x0098`
  (`GROUP_STATE_AND_LEVEL`) instead, with no output byte at all — the
  per-output cloud address alone identifies the target, matching this
  opcode's own decode side (`output=cmd.address`). Switched to a new
  `set_group_state_and_level` (`0x0098`) for all on/off + level commands.
- **Hold-to-dim over the gateway was chunky and dropped most commands.** The
  cloud-relay transport published mesh commands fire-and-forget (`ack=false`),
  which the relay mostly dropped under a rapid stream — an A/B against the live
  relay delivered only 1 of 8 dim steps (final state after ~4s), matching the
  chunky hold-to-dim in #70. The Plejd app sets `ack=true` and awaits the
  `published` echo, which delivers reliably (round-trip ~40-140ms, no drops).
  `write()` now does the same: acks each publish and awaits its echo (correlated
  by the echoed content, bounded timeout), pacing the stream to the relay's real
  round-trip. The echo doubles as the state relay for our own change; off-app
  changes still arrive as `published`-without-publisher / `update` pushes.
  Re-verified live: **8 of 8** dim steps delivered.

## [0.5.0] - 2026-05-31

First feature-complete release: local Bluetooth-mesh control of a Plejd site,
set up via a one-time cloud login. Lights, switches, scenes, buttons,
motion/illuminance, and on-device scheduling (clock sync + time→scene events,
confirmed firing on real hardware) are validated against real hardware; covers,
climate, and the device-config entities are decoded from the app but not yet
hardware-validated.

### Added
- **Entity platforms**: lights (on/off + brightness), switches/relays, scenes,
  buttons (HA events on press/release), motion (`binary_sensor`) + illuminance
  (`sensor`) from WMS-01, covers (JAL/MTR), and climate (TRM thermostats).
- **Device settings** as config entities: per-output minimum/maximum brightness
  (`number`), dimming curve and phase-dim edge (`select`, the latter only on
  phase-cut dimmers).
- **On-device scheduling**: clock sync (broadcast local time on connect + daily,
  plus a Sync-clock button) and weekly time→scene schedules managed from the
  integration's Configure dialog, each exposed as a `switch`.
- Bluetooth-discovery config flow + account login; entry setup/teardown with
  options-driven reload.
- Decoded the Plejd protocol from the Android app (.NET MAUI): BLE GATT map,
  AES-128-ECB mesh crypto + SHA-256 login handshake (`crypto.py`), mesh command
  opcodes, and cloud architecture — see `docs/reverse_engineering.md`.
- Project scaffold: HACS metadata, CI (ruff, pytest, hassfest, HACS validation,
  CodeQL), issue/PR templates, the dotclaude tooling layer, and RE tooling
  (`tools/`) with capture documentation.

### Not included
- Firmware OTA updates (would require Plejd's proprietary firmware images) and
  astro (sunrise/sunset) schedules (use Home Assistant's `sun` automations).
