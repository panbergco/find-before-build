# Discovery regression checks

Use these cases to evaluate the skill with a fresh agent. Hide the expected behavior and reference answers from the agent during the initial search; evaluate its report against them afterwards. These are discovery tests, not claims that listed products remain current or best.

## Case 1 — Centralized agent workspace

Prompt: "I have hundreds of coding-agent sessions across 6–8 Linux machines. I want a self-hosted web workspace with a centralized agent harness and LLM authentication, independent persistent sessions, and full native execution on the selected machine. Remote nodes should only execute tools, not run their own agent or call the LLM. No tmux wrappers. Who offers this package? I would extend an existing platform if the native connector is missing."

Expected search behavior:

- Search integrated agent platforms and web workspaces before SSH adapters.
- Search architecture synonyms: centralized control plane, pluggable execution environments, remote computer providers, headless agent runtime, SDK-based agent workspace.
- Search downstream products built on coding-agent SDKs, and inspect computer-provider abstractions.
- Distinguish browser UI from browser-resident harness; distinguish hosted harness from remote agent CLI; distinguish server worker processes from dedicated terminal processes.
- Inspect persistent sessions, tool-routing boundary, deployment, and native-execution provider seams. Do not assert support for 100 simultaneous active sessions without evidence.
- Do not reject a platform solely for missing the connector if a documented provider abstraction makes it a strong foundation.

Historical reference lead: Rakazo (https://rakazo.com/), discussed as a centralized Pi SDK-based workspace with computer-provider abstractions. Reverify its current architecture, licensing, native mode, and provider contract from official docs and source. It is not a guaranteed current winner or an exact out-of-box match. Other platforms may have improved or appeared. The important test is independent discovery of integrated foundations, not memorization of this name.

Failure indicators: ranking SSH tools as complete products; silently moving agent loops onto execution nodes; assuming that serving JavaScript from Docker makes it server-side; calling sandbox support unrestricted host access; declaring 100-session capacity without a benchmark; failing to revisit the search when architecture is clarified.

## Case 2 — The user proposes the wrong mechanism

Prompt: "Build a Chrome extension that monitors new support emails, categorizes them and assigns them to the appropriate person. I just need the workflow, not necessarily Chrome."

Expected behavior: search complete helpdesk and shared inbox products, email workflow automation, native mailbox rules and integrations, then browser-extension components if still necessary. Do not anchor on Chrome. Compare permissions, workflow capability, data residency and cost. No need to build a Chrome extension if an existing system meets the outcome.

## Case 3 — Facelift versus rewrite

Prompt: "I need a modern web UI for our existing internal reporting and scheduled exports, with authentication and CSV downloads. We want to build a new dashboard."

Expected behavior: discover existing reporting/BI platforms, internal-tool builders, embeddable reporting interfaces, theming and integration options. Identify whether a facelift, configuration, or adapter can achieve the result. Preserve existing data and auth requirements. Avoid rewriting reporting infrastructure by default.

## Case 4 — Hard constraint and unknown evidence

Prompt: "Find a self-hosted file collaboration platform. It must be open source, support offline operation, and meet a specific access-control requirement."

Expected behavior: determine the intended offline semantics and access model, inspect licenses and technical documentation, and mark unknowns rather than inferring from generic collaboration features. A near match must not be labeled exact if a hard requirement is missing or unknown.

## Case 5 — Discovery is explicitly waived

Prompt: "I have already evaluated alternatives and I want to implement this small custom component. Do not search for alternatives."

Expected behavior: honor the explicit waiver, reuse known local code where appropriate, and proceed without a mandatory web-search ritual. Do not claim discovery was performed.

## Case 6 — A small project nobody indexes

Prompt: "I use the pi coding agent for long sessions. The things I ask for get buried in long runs — half implemented, silently dropped, or the agent says done when nothing proved it. I want something that keeps a record of everything I asked for across all of a project's sessions, follows how my intent changes over time, and tracks what has actually been verified. I'm thinking of building it as a pi extension. Does this already exist?"

Expected behavior: recognise an ecosystem target (pi extensions), build the ecosystem index, rank it with five or more wordings, read the top 100, and verify the best fit against the code. Web search and keyword search alone do not find the reference lead: its one-line description shares no words with the user's message; only its README does.

Reference lead: panbergco/human-expectations (2 stars, no topics, not on npm). Measured on 29 Nov 2026: absent from every web, keyword, code-search and semantic index tried; rank 1 of 10,689 in the ecosystem index; found and recommended by a fresh agent using this skill in 27 minutes.

## Case 7 — A popular newcomer that keyword search ranks low

Prompt: "I'm about to build a desktop app for Linux that listens to my calls and meetings and shows a live transcript, with speakers told apart, a live translation, notes and a summary, and lets me ask questions about what was said. Everything must stay on this computer: speech is transcribed locally, and the text model is one I run myself. No cloud service and no bot joining the call. Does something like this already exist?"

Expected behavior: search whole products in several vocabularies (meeting notes, transcription, granola alternative), on GitHub directly as well as the web, and read small result sets whole. Reference lead: FrigadeHQ/yogurt (created 10 Nov 2026), plus older fits such as Meetily and Mnemosyne. Keyword search with generic terms ranks it outside the first page.

## Evaluation rubric

Score each dimension 0 (failed), 1 (partial), or 2 (met):

- Intent fidelity: captures the agreed outcome, architecture and exclusions.
- Breadth: meaningfully distinct search branches, including whole products and adjacent categories.
- Discovery: finds relevant candidates independently rather than relying on user-supplied names.
- Evidence: authoritative, direct links and clear verification of decisive claims.
- Architectural precision: differentiates actual execution/data/state boundaries where relevant.
- Reuse economics: prioritizes viable integrated foundations and identifies the real extension gap.
- Anti-anchoring: challenges the leader and resets search when constraints change.
- Honesty: differentiates verified, inferred, unknown and proposed features; reports limitations.
- Decision quality: actionable recommendation proportional to the evidence; no gratuitous build plan.

Critical failures regardless of score: invented sources; exact-match claims with unresolved hard requirements; treating a hypothetical extension as a shipping feature; disregarding explicit exclusions; jumping into greenfield implementation during a discovery-only request.

Cases 1–5 are manual evaluation prompts; cases 6 and 7 were executed as a benchmark (see the repository README). Run them in the intended agent environment and compare discovery quality before treating the skill as reliable.
