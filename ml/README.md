# Machine learning and reconstruction

- `data/`: future dataset adapters and preprocessing source code.
- `training/`: future training source code and configuration interfaces.
- `evaluation/`: future metrics and reproducible evaluation source code.
- `reconstruction/`: future computer vision/3D pipeline source code.

`reconstruction/` now contains the owner-authorized pretrained MoGe-2 baseline,
geometry processing and experimental partial room module. See docs/PHASE1.md.
These are source directories, not binary storage. Payloads go to root `data/`,
`models/` and `artifacts/` or external locations. No architecture, framework,
training framework or training implementation has been chosen beyond this scoped
pretrained inference baseline.
