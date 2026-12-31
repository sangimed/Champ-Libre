# Champs-Libre Studio design audit

Studio is an Impeccable **Operate** surface. The main tasks are configuring a camera, checking the feed, and controlling or recovering a session. The monitor, telemetry, and separate session panel give those tasks a recognizable structure.

## Audit health

| Dimension | Score | Evidence |
| --- | ---: | --- |
| Accessibility | 2/4 | Native controls, visible keyboard focus, and status regions are present. Session commands lose focus, and preview failure lacks an announcement. |
| Performance | 3/4 | Studio ships plain HTML, CSS, and JavaScript. Polling rewrites several unchanged UI values. Real-stream performance remains unmeasured. |
| Theming | 3/4 | The documented dark palette matches the core CSS variables. Several functional colors are missing from the design reference. |
| Responsive design | 2/4 | Narrow layouts fit horizontally and Settings works by tap. Stop requires scrolling away from the live preview. |
| Implementation integrity | 3/4 | **Pass.** The interface is coherent and specific to camera operation. Rendered Impeccable scans found zero primary findings at both sizes. |
| **Total** | **13/20** | **Acceptable.** Fix session controls and recovery feedback first. |

Seven issues were identified, with 0 P0, 3 P1, 3 P2, and 1 P3. Severity reflects effect on camera operation and accessibility. The score is a point-in-time heuristic.

## P1 follow-up

The three P1 fixes now have browser verification. The preview toolbar exposes Stop on narrow screens while connecting and live. Keyboard focus moves to an available session control after Start or Stop, and a failed command restores focus for retry if the user has left it in place. The fullscreen view includes a visible Exit full screen button and returns focus to the invoker when available.

The follow-up passed at 320, 390, and 1440 CSS px in Chromium. It covered keyboard commands, failed Start, focus retained after the user moves it, touch-simulated Stop during connection and streaming, and stopping in fullscreen. Live and fullscreen screenshots are under `.impeccable/audit-evidence/p1/`. The findings and score below describe the original audit. Hardware verification remains open.

## Findings and roadmap

| Priority | Finding and impact | Work and acceptance criteria |
| --- | --- | --- |
| **P1** | **Stop is beyond the live monitor on mobile.** At 320×740, Stop begins at document y=1262, below the preview, telemetry, log, and locked settings. The Settings shortcut jumps to the session heading. The operator must then scroll down to stop. See [the session actions](../camlink/studio/index.html#L186) and [the single-column layout](../camlink/studio/studio.css#L460). | `$impeccable adapt` Make the active Stop action discoverable from the monitor in Connecting and Live. Verify at 320 and 390 CSS px with touch and keyboard. Preserve access to settings and the log. |
| **P1** | **Start drops keyboard focus.** Pressing Enter on Start moved focus to `BODY` in the simulated Connecting phase. The pending-action render disables the focused button, and the next render provides no focus handoff. This makes the follow-up Stop action harder to reach. See [the render and command paths](../camlink/studio/studio.js#L205). [WCAG 2.2 focus order](https://www.w3.org/WAI/WCAG22/Understanding/focus-order.html) is the relevant criterion to verify. | `$impeccable harden` Preserve or restore a logical focus destination after Start, Stop, and command failure. Test the next Tab from each transition and preserve focus if the user has already moved elsewhere. |
| **P1** | **Fullscreen hides the control that exits it.** Chromium fullscreen contains only the preview stage. The button receives an Exit full screen label but sits outside the fullscreen element. Browser-level exit remains available where supported. See [the preview toolbar and stage](../camlink/studio/index.html#L35) and [the fullscreen handler](../camlink/studio/studio.js#L341). | `$impeccable harden` Provide a visible, focusable exit control in fullscreen and return focus to the invoking control on exit. Verify keyboard and pointer operation and test touch on a browser that supports the Fullscreen API. |
| **P2** | **Preview failure is visually clear in the monitor but absent from the status announcement.** A failed preview request produced “Preview unavailable” while the session remained Live and incoming telemetry continued. The retry message is outside the status region. This makes preview-only failures harder to notice when working away from the monitor or using assistive technology. See [the preview retry logic](../camlink/studio/studio.js#L185) and [the status region](../camlink/studio/index.html#L32). | `$impeccable clarify` Distinguish the preview connection from the camera session and announce preview loss and recovery once per transition. Confirm that live telemetry remains meaningful and retries do not repeat announcements. Verify with a screen reader against [WCAG 2.2 status messages](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html). |
| **P2** | **Virtual camera shows an enabled switch beside “Disabled” before startup.** The switch describes the requested setting, while the status describes the current output. Their proximity makes the idle state read as contradictory. See [the output control](../camlink/studio/index.html#L173) and [runtime status mapping](../camlink/studio/studio.js#L156). | `$impeccable clarify` Give the requested setting and runtime status distinct wording. Check idle, pending, active, unavailable, and disabled states. |
| **P2** | **The action row falls below the initial viewport with a saved LAN profile.** At 1440×900, Start begins at document y=989. The operator finishes configuration in the right column and has to scroll to start. At 390×844, the saved-profile RTMP variant puts it at y=1817. See [the LAN fields](../camlink/studio/index.html#L145) and [the session footer](../camlink/studio/index.html#L186). | `$impeccable layout` Keep Start discoverable in tall LAN and RTMP configurations. Verify visibility and logical tab order with a saved credential, expanded settings, and a server error. |
| **P3** | **The design reference omits several functional colors.** The source scan flagged the camera stage, control borders, selected-mode styling and error surfaces. Named variables already exist for some of these. See [the CSS tokens](../camlink/studio/studio.css#L1) and [the current design reference](../DESIGN.md). | `$impeccable document` Record the existing roles for stage, control outline, selected mode and error surface. Re-run the detector to review remaining advisories. |

After these fixes, finish with `$impeccable polish` and rerun `$impeccable audit` across idle, connecting, live, stopping and recovery. Confirm session control and preview recovery on a supported camera in Live View and on an Action 4 for RTMP. Profile a sustained stream before optimizing the polling render. Source review showed unconditional telemetry and form-hint writes on the 800 ms poll, with camera options and unchanged log text already guarded.

## Rendered evidence

The real loopback Studio server rendered idle with a synthetic saved LAN profile and camera registry entry. Chromium request interception drove scanning, connecting, live, stopping, a session error, a rejected Start command, preview loss, and server unavailability. The live fixture used a single labeled JPEG color-bar frame. It exercised the browser preview path without measuring MJPEG throughput or operating a camera.

| Evidence under `.impeccable/audit-evidence/` | What it shows |
| --- | --- |
| `idle-desktop.png`, `idle-mobile.png`, `rtmp-mobile.png` | Saved LAN configuration, narrow layout, and RTMP-specific fields exposed by a synthesized tap |
| `scanning-desktop.png`, `connecting-desktop.png`, `live-desktop.png`, `live-320.png`, `stopping-desktop.png` | Session transitions, test feed, incoming metrics, and mobile Stop placement |
| `preview-failure-desktop.png`, `error-desktop.png`, `command-error-desktop.png`, `offline-desktop.png` | Preview retry, session log, failed action, and local server loss |
| `impeccable/`, `browser-results.json`, `replay.cjs` | Two Impeccable captures, browser measurements and axe output, and the local replay script |

- Microsoft Edge Chromium 159 headless rendered 1440×900, 390×844 and 320×740. No horizontal overflow or JavaScript page errors were observed. Playwright synthesized touch taps for the mobile Settings shortcut and RTMP selection. Keyboard navigation reached the log, controls, Start, and Quit in order before the state transition.
- axe-core 4.11.1 reported zero automatic violations in desktop idle, mobile RTMP, and desktop live. Contrast over the placeholder gradient remained a manual check in the first two states. Physical touch devices, browser zoom, screen readers, real camera and virtual camera output, and sustained frame performance remain unverified.
- The source detector flagged the initially hidden preview image because it has no static `src`. The client assigns the source only when live video is available, and the captured idle, live and retry states confirm the intended behavior. The grid advisory refers to the no-signal viewfinder treatment, and the “blank.” wrap advisory is minor copy polish. No detector rules were suppressed.

## Integration and reproducibility

After the Champs-Libre rename, Design Slop Cop scored the loopback Studio preview 7/100 on both runs. Its only finding, “Perma dark,” is a false positive for the intentional dark palette specified in DESIGN.md.

The audit used a local Impeccable 4.13.11 installation. Install that skill locally to rerun the launcher commands below.

- Both installed skill copies report Impeccable 4.13.11. Their scripts and checksum manifests match and pin engine 0.1.46. Harness-specific skill and reference text uses the corresponding launcher path and command syntax. A fresh Windows cache downloaded the x64 engine successfully and its SHA-256 matched the vendored manifest. Both Windows launchers and both POSIX launchers under Git Bash reported the expected version. Native macOS and Linux were outside this check.
- `doctor --json` returned no findings and found the rule registry. `hooks status` reported Codex and GitHub wiring with defaults and no detector overrides. The Windows Codex hook handled a synthetic edit event and returned a finding. The two shell hook commands ran under Git Bash. Host-level Codex trust and Copilot activation were outside this check.
- The local POSIX hooks invoke the launchers with `sh` so they also work without executable bits. The audit checkout uses `.git/info/exclude` for the local skills, hooks, hook state, private config, and browser evidence. Studio uses Impeccable's default code-led Operate workflow.
- All 34 Python tests passed with `.venv/Scripts/python -m unittest discover -s tests`. `node --check camlink/studio/studio.js` and `git diff --check` passed. Only integration files and this report were edited.

To reproduce the rendered idle captures, start Studio on a loopback port with demo settings, then run `impeccable shot` and `impeccable detect` against its URL. The Windows setup below matches the audit without using a real profile or registry. Run the server command from the repository root in one terminal.

```powershell
.venv/Scripts/python -u -c "import champs_libre; from types import SimpleNamespace; from camlink import studio_server as s; s.webbrowser.open = lambda url: None; s.CameraRegistry = lambda: SimpleNamespace(last_used=lambda: {'name':'Demo Osmo Action 4','address':'fixture','host':'192.0.2.10'}); s.StudioProfile = lambda: SimpleNamespace(load=lambda: {'network':'lan','ssid':'Demo-Studio','remember_password':True,'password_saved':True}); s.launch(champs_libre, 18765)"
```

In another terminal, run the commands below. The local replay script uses Edge's standard Windows installation path and requires Playwright Core 1.58.2 and axe-core 4.11.1. Install those into a temporary directory and expose its `node_modules` to Node through `NODE_PATH` when replaying.

```powershell
.agents/skills/impeccable/scripts/impeccable.cmd shot http://127.0.0.1:18765/ --viewport 1440x900,390x844 --full --out .impeccable/audit-evidence/impeccable
.agents/skills/impeccable/scripts/impeccable.cmd detect http://127.0.0.1:18765/ --viewport 1440x900
.agents/skills/impeccable/scripts/impeccable.cmd detect http://127.0.0.1:18765/ --viewport 390x844
node .impeccable/audit-evidence/replay.cjs
```
