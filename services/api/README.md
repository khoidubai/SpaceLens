# AI backend boundary

`visual_demo/` is the owner-authorized loopback FastAPI application for Phase 1.
It serves the local Three.js viewer and runs the existing MoGe-2 pipeline through
one isolated GPU worker at a time. See [local demo instructions](../../docs/VISUAL_DEMO.md).
The future mobile/backend integration and deployment architecture remain separate
decisions; the demo does not create a public API or deploy a Unity application.
