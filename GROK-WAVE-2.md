# Grok Build Wave 2 parity (Terminal UI)

Five packages are added to the native draft catalog. Skills are opt-in, and no Wave 2 package grants permissions or changes delivery. No subagent or LSP surface is needed: neither supplies the missing host lifecycle, authorization, or rendering boundaries.

| Repository | Class | On Grok |
| --- | --- | --- |
| `axiom-safe-tools` | Skill only | Routes to the eight existing browser pages. The person handles data and approvals in their browser, not Grok. No automatic lookups or browser control. |
| `hermes-expect` | Hooks (partial) | Native pre/post `search_replace` observer reuses the reviewed A933/A934f receipt, engine and tick. No shell/send readback, skill-edit gate, cron or Kanban. |
| `hermes-consent-network` | Hermes-specific | Requires authenticated A2A ingress, pre-model withholding, and an owner-identity-bound gateway response. Subagents and tool hooks cannot supply that authorization chain. |
| `hermes-handydandy` | Skill only (partial) | On-demand five-section handoff. No per-request context counters, output notices, injection, or restart. Compaction events alone cannot reproduce those semantics. |
| `hermes-front-desk` | Hermes-specific | Requires Hermes Kanban, cron and gateway intake plus orchestrator injection and owner-approved routing. Grok's `Notification` event does not expose those inputs or destinations. |
| `hermes-repeat-pause` | Hermes-specific | Requires scheduler job identity, completion outcome, final-output rewrite and `[SILENT]` delivery suppression. `Stop` observes a turn; it cannot suppress a delivery. |
| `hermes-handsoff-handoff` | Hermes-specific | Requires the Hermes Desktop session/composer APIs and HandyDandy's runtime handoff signal. Grok subagents are not a new owner chat. |
| `hermes-parity` | Hermes-specific | Replay harness instruments two Hermes source trees, builds requests and stubs dispatch. Passive Grok hooks cannot substitute for checkpoints and scripted runners. |
| `escalation-desk` | Skill + MCP (partial) | Read-only classification via the existing default action gate. No watcher, queue, dispatch, replies, or permission enforcement. |
| `mcpc` | Skill only (partial) | Adapts Apify's skill as human-run schema inspection for a known local stdio fixture. No agent shell, remote session guidance, proxy, login, payment or tool execution. |
| `halo` | Not a Hermes plugin; out of scope | The supplied `53fe34ad` checkout is a mirror of White Circle's GPU training toolkit, not an Axiom or Hermes runtime integration. Its repo-development skills are not a port of a Hermes plugin. |

## Install roots, checks and release gates

Four Wave 2 entries use the repository root (no `source.path`); Expect uses `claude-plugin/expect` to share the reviewed Claude implementation. Draft entries use all-zero placeholder SHAs. After AXIOM commits/exports and coordinates Expect's already-reviewed but unpublished base, replace only the applicable placeholder pins with exact public commits. The strict checker validates pin format, not reachability. Preserve Wave 1 entries; verify all pins from a clean temporary installation before publication. No upstream marketplace submission is part of this work.

- `axiom-safe-tools`: `npm test`; preview routes with nonsensitive input only. Check `/safe-tools` does not ask for or ingest private material. The simple preview does not provision the Key Leash worker CSP header.
- `hermes-expect`: in repo root run `python3 -m unittest discover -s tests`. On Grok 1.0.52 check discovery loads the two native `search_replace` hooks once, then exercise inactive state, a synthetic whole-file write and replacement, an engine tick, and unpaired/truncated/backgrounded/failure and missing-handler controls. An allowed or failing observer must not affect a tool decision. Confirm actual tool name/output and absence of a second Claude compatibility hook; fixtures are based on the public Grok source and do not prove dispatch on the installed binary.
- `hermes-handydandy`: `cd tests && python3 -m pytest --rootdir=.`; confirm `/handoff` can only be invoked explicitly and the fresh session is started by the person.
- `escalation-desk`: `python3 -m unittest`; confirm `/escalation-review` lists the one read-only MCP tool and an ordinary/unknown/sensitive mixed plan produces the expected indexes without any dispatch or file changes. Enable trust only in a synthetic test workspace.
- `mcpc`: `node --test test/grok-package.test.mjs`; confirm `/mcpc-inspect` prints guidance, no shell runs or remote sessions. For a human-run positive control, list tools in a local stdio fixture. Apify owns the underlying CLI. No third-party release or upstream changes are requested.
- `axiom-plugins`: `python3 tests/test_grok_catalog.py --checkouts /home/cua/repos` checks the manifest paths and active surfaces. `python3 scripts/check_grok_catalog.py --draft` should pass before export. The default strict check must reject any remaining all-zero pin.

References: [Grok plugins and skills](https://docs.x.ai/build/features/skills-plugins-marketplaces), [native hook contracts](https://docs.x.ai/build/features/hooks), [MCP](https://docs.grok.com/build/features/mcp-servers), [remote catalog source format](https://github.com/xai-org/plugin-marketplace#catalog-format), and [public `PostToolUse` serialization](https://github.com/open-grok/open-grok/blob/c1b5909ec707c069f1d21a93917af044e71da0d7/crates/codegen/xai-grok-shell/src/session/acp_session_impl/tool_calls.rs#L530-L628). Target: Grok Build Terminal UI 1.0.52. The Agents Window is not verified here.
