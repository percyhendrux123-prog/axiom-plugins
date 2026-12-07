# Grok Build Wave 1 parity (Terminal UI)

This is the native side of the Wave 1 ports. A matching event name is not behavioral parity. The scoped Grok layers leave the Claude and Hermes entry points in place. A plugin without a safe native guard seam ships advice only, not an imitation veto or a proof tool.

| Plugin root | Parity | Claude → Grok event map and limitations |
| --- | --- | --- |
| `axiom-shield/claude-plugin/shield` | Needed shim (partial) | `tool.check` / `tool.call` → `PreToolUse` for M1 taint and M2 outbound arguments; `session.start` / `turn.start` → no reset (durable session marker); no `tool.describe`, `tool.offer`, `turn.step`, or owner-bound `command.run` equivalent. |
| `send-lock-kit/plugins/send-lock` | Needed shim | `PreToolUse` → `PreToolUse` (all tools). |
| `caution-wet-paint/claude-plugin/wet-paint` | Works natively | No Claude setting/mod hooks; Grok commands and skill call the same local runner. |
| `hermes-gatekeeper/claude-plugin/gatekeeper` | Needed shim (stricter) | `PreToolUse` → `PreToolUse` (no matcher); `PostToolUse` → `PostToolUse` (observation only). |
| `hermes-standing/claude-plugin/standing` | Not portable (guide only) | `session.start` / `session.end` have Grok lifecycle counterparts; `tool.check`, Standing proof / task / record `tool.call`, and owner `command.run` lack the same identity, gate and administration surfaces. |
| `hermes-tripwire/claude-plugin/tripwire` | Needed shim (partial) | `PermissionDenied` → `PermissionDenied`; `agent.spawn` has `SubagentStart` as an observation, but `tool.check` / refusal-specific `session.append` have no equivalent refusal detail. |
| `hermes-axioma/claude-plugin/axioma` | Not portable (skill only) | `session.start` → `SessionStart` without mod registration; `prompt.context` / `turn.start` have no equivalent context injection; `command.run` → opt-in skill; `tool.call` / `ui.render` have no matching approval card or rendering seam. |
| `hermes-axiom-agent/claude-plugin/axiom-agent` | Works natively (skills) | No Claude hooks. Doctrine text and Grok-specific status skill. |
| `hermes-run-receipts/claude-plugin/run-receipts` | Needed shim | `SessionStart`, `SessionEnd`, `PostToolUse`, `PostToolUseFailure`, `Stop`, `StopFailure` → same-name Grok events. |
| `hermes-declines/claude-plugin/declines` | Not portable (guide only) | `session.start` has a lifecycle analogue; `tool.check` lacks decline origin and argument-bound identity; `classic.PostToolUse` / `classic.PostToolUseFailure` → same-name observation only; `turn.step` / `turn.complete` cannot correlate Claude denials; `command.run` → guide only. |
| `hermes-chiron/claude-plugin/chiron` | Not portable (skill only) | `UserPromptSubmit` → Grok `UserPromptSubmit`, but there is no documented `additionalContext` equivalent. Hook intentionally not installed. |
| `hermes-axiom-coach/claude-plugin/coach` | Works natively (skill) | No Claude hooks; shared `lite` skill. |
| `hermes-axiom-coach/claude-plugin/coach-full` | Works natively (skills) | No Claude hooks; ported setup and connector workflow skills. |
| `hermes-axiom-coach/claude-plugin/lite` | Needed shim | `session.start` / `tool.call` tool registration and dispatch → local MCP `tools/list` / `tools/call`. |

## Before release

This catalog uses **draft all-zero SHA placeholders**. AXIOM must export `grok-port`, verify on the real Grok Build 1.0.52, and fill each `source.sha` with the exact full commit deployed to the public source. The three Coach entries share one repo pin. Validate with `python3 scripts/check_grok_catalog.py` (strict by default); `--draft` is for local staging only. A passing format check does not prove a ref is public. After publication, verify a marketplace install in a clean temporary home. No upstream marketplace submission is part of this work.

Use scratch installations and synthetic calls. First inspect each root in the real CLI: confirm only native event entries, enabled/trusted status, handler launch, `skills`/`commands` overrides, and Lite's MCP discovery. Then exercise both an allowed local action and a blocked fake send for Send-Lock and Gatekeeper, plus missing handler/crash/timeout, truncation and an unknown call. For Shield, exercise a recognized untrusted source followed by a fake send, or egress of a synthetic scanner canary. A clean ordinary send is not a Shield positive control. For Wet Paint, use the synthetic demo, verify, and an unsafe/missing trace; it is not a fake-send veto. A hook listed but not dispatched (disabled, untrusted, bypassed, or on another host surface) provides no veto.

The native docs and current upstream source distinguish PascalCase config keys from snake_case primary event values; current source adds PascalCase in a snake-key alias. Native tool IDs and input/result fields must be checked against the exact installed CLI before publication. Gatekeeper leaves pending any send result it cannot prove; receipts do not assume completion from an absent answer. None of these plugins is a host sandbox or substitutes for the owner's permission policy.

The offline install-root checks run via both `python3 -m unittest discover` and `python3 -m pytest`. By default they look for sibling checkouts and report skips for missing repos; set `AXIOM_GROK_CHECKOUTS` to a staged checkout directory to require every catalog root. The standalone `python3 tests/test_grok_catalog.py --checkouts DIR` remains available.
