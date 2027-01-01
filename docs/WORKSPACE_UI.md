# ERNESTO workspace

A browser interface for the local API at 127.0.0.1:8000.
See the [README](../README.md) for installation.

Start with python ernesto_workspace.py serve and open
the local URL. The browser connects automatically without
requiring an API key. Optional manual authenticated API
connection remains available. Manual credentials are retained
only in browser-tab memory.

The domain shown in the header is the configured backend
domain (software by default).

## Workflow

- **Segment QA:** load the example or enter English source and a translation. Run a check; inspect evidence, request a controlled repair proposal, export JSON or create a review session.
- **File QA:** select a supported format; JSON requires a source resource, and JSON/PO require a target language. Add optional TBX. A file audit may create a session; original files remain unchanged.
- **Human review:** open the session UUID or use the button after analysis. Enter your reviewer name. Choose Confirm error, Dismiss finding or Defer for review; only confirmation enables severity. Type the reason and save. Revision conflicts reload the current session, and the decision must be reconfirmed. Export audit JSON if authorized.
- **Research:** load four aggregate metric rows when available. Provisional labels and generalization limitations remain visible; private corpora and reviewer text are not returned by this endpoint.

## Identity and accessibility

Ernesto Orange (#C44B18) primary actions, deep warm charcoal (#26221F) navigation, ivory surfaces and an original cat/checkmark brand asset. The mark was created with image generation for this project and does not derive from a third-party mascot. Native semantic controls, visible focus, accessible navigation and explicit labels are maintained. No remote assets, analytics, third-party fonts or scripts. All asset paths are explicitly allowlisted; the existing CSP is not relaxed.

## Verification

Static UI, host/origin rejection, authentication, review persistence and the brand asset are covered by tests. Desktop Safari smoke checks passed on 1 January 2027 for segment QA, CSV reports, review confirmation/history, dismissal severity gating, unsupported repair proposals and all four research cohorts. Mobile and Chromium remain unverified. Real-model verification requires the pinned local cache. See [limitations](LIMITATIONS.md) and [security policy](../SECURITY.md).
