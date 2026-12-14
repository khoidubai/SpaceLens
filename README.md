# SpaceLens

**Low-Cost Mobile-Based 3D Room Reconstruction and Interactive Interior Design**

## Phase 1A — Manual room editor

New [Phase1C single-image segmentation/removal](http://127.0.0.1:8765/phase1c):
upload,inspect individual object masks,select objects and run actual2D inpainting.
Download result/mask;no3D required. [Usage,measurements and limits](docs/PHASE1C.md).
Model selector now offers SD-ControlNet and experimental LaMa. PowerPaint v2.1
ran in its own environment but remains disabled after mixed removal quality.
[Actual matched20px runs and VRAM/time](research/experiments/PHASE1C_003.md).
Recognition can miss objects;small-picture removal is promising,TV remains a
failure example.1A/1B pages remain available separately.

The current proposal helper is available separately at
[Image proposals](http://127.0.0.1:8765/phase1b): real single/multi-image
reconstruction, visible plane candidates, unknown-value review and transfer
into a separately saved1A editor copy. [Phase1B setup and scope](docs/PHASE1B.md).
Keep the manual1A page open alongside1B for comparison; transfer preserves it.
Owner correction (14 December 2026): intended1B reconstructs a furnished room
and removes furniture to produce an empty architectural3D room. That target
is not implemented; the existing helper does not perform object removal.
The [actual isolated defurnishing pilot](research/experiments/PHASE1B_003.md)
fits the tested8GB profiles but fails empty-room quality; it is not enabled in1B.
The subsequent [MVInpainter pilot](research/experiments/PHASE1B_004.md) ran2/4/8
views in its own environment: selective removal on the official sample is
promising; difficult Desk comparisons remain mixed. Actual images/exports and
VRAM/time evidence are saved.1A and the running app remain unchanged.

The new main page [SpaceLens Room Studio](http://127.0.0.1:8765/) creates an
editable rectangular room from user-entered dimensions. Add/edit/delete doors,
windows and columns; orbit/zoom/pan; save/open room.json and export the actual
GLB. Reference photos are optional and stay local. EN/VI and browser autosave
are supported. These are user-defined parameters, not automatic measurements.
See [setup, geometry contract and usage](docs/PHASE1A.md).
The manual editor now also includes20basic furniture/object types with drag/drop,
move/resize/rotate/recolor/delete and JSON/GLB persistence. Try the independent
[furniture demo](http://127.0.0.1:8765/?demo=furniture);existing manual drafts remain.

The previous AI reconstruction demo is retained at
[/reconstruction](http://127.0.0.1:8765/reconstruction), and the Laboratory stays
at [/lab](http://127.0.0.1:8765/lab). Existing model pipelines/weights/environments
are preserved for1B. The following baseline sections describe earlier work.

Repository giữ infrastructure/shared memory và đã chạy thành công baseline Phase 1 theo
yêu cầu mới: pretrained MoGe-2 cho ảnh RGB indoor, xuất geometry quan sát được,
metadata và số đo thực nghiệm. Xem [hướng dẫn Phase 1](docs/PHASE1.md) và
[so sánh model chính thức](research/survey/PHASE1_MODELS.md). Unity là viewer dự
kiến trên macOS; mobile deployment và Phase 2-5 chưa thuộc phạm vi task này.
Kết quả thực nghiệm và giới hạn nằm trong
[báo cáo baseline](research/experiments/MOGE2_HOUSEINDOOR_001.md).

Web demo local: [mở SpaceLens](http://127.0.0.1:8765/) sau khi chạy
`.\.venv-moge2\Scripts\python.exe scripts/serve_visual_demo.py`.
Xem [setup/view/export](docs/VISUAL_DEMO.md) và
[multi-view MapAnything, test cases và so sánh](docs/MULTIVIEW.md).
MoGe-2 và MapAnything dùng hai môi trường riêng; giữ nguyên baseline để đối chiếu.
Ảnh phòng cá nhân có thể bổ sung sau qua upload, không cần cài lại project.
Đã chạy thực tế MapAnything Apache V1 với hai ảnh trên RTX 4060 Laptop 8 GB;
xem [số liệu và giới hạn](research/experiments/PHASE1_MULTIVIEW_001.md) và
[bàn giao Windows → macOS](docs/handoffs/MULTIVIEW-001-windows-02.md).

## Reconstruction Laboratory

Mở [SpaceLens Laboratory](http://127.0.0.1:8765/lab): Model Manager, Dataset Manager,
Playground, benchmark tuần tự và lịch sử thí nghiệm. MoGe-2 / MapAnything được giữ
nguyên; DA3 Small/Base/Large và Pi3X đã chạy inference thật trên RTX 4060 Laptop.
VGGT-Omega bị chặn quyền tải checkpoint; LoopVGGT chưa tương thích checkpoint hiện có.

Xem [setup và hướng dẫn benchmark](docs/LABORATORY.md),
[survey/model registry](research/survey/LAB_MODELS.md),
[hướng dẫn chụp và reference](docs/DATASET_CAPTURE.md) và
[bàn giao LAB-001](docs/handoffs/LAB-001-windows-01.md).
Accuracy và kích thước phòng còn thiếu luôn N/A/null khi chưa có reference phù hợp.

## Cấu trúc

```text
AGENTS.md                 Quy tắc bắt buộc cho mọi agent
PROJECT_CONTEXT.md        Mục tiêu, phạm vi, trạng thái tích hợp
PROGRESS.md               Thay đổi, kiểm thử, blockers, bước tiếp theo
TODO.md                   Task ID, owner, branch và acceptance criteria
DECISIONS.md              ADR và các quyết định còn chờ
apps/mobile/              Mobile client; framework chờ survey
services/api/             Local FastAPI research demo; production backend chờ survey
packages/contracts/       Hợp đồng API/scene trong tương lai
ml/                       Source data adapters/training/evaluation/reconstruction
research/survey/          Technical survey và evidence matrix
research/experiments/     Tóm tắt thí nghiệm nhỏ, có thể tái lập
environments/             Quy tắc dependencies và môi trường theo OS/component
configs/                  Base + OS examples + local overrides bị ignore
scripts/                  Bootstrap, doctor, Git guard, checksum
tests/                    Kiểm thử infrastructure bằng standard library
manifests/                Metadata/checksum, không chứa binary payloads
data/ models/ artifacts/  Cache cục bộ; payloads bị ignore
docs/                     Git workflow, artifact policy, templates, handoffs
.github/                  CI matrix và PR template
```

## Setup Windows — PowerShell

Cần Git và Python 3.12 cho infrastructure. Với clone mới, thay URL mẫu bằng
private repository thực tế; không đưa token vào URL:

```powershell
git clone git@github.com:OWNER/SpaceLens.git
Set-Location SpaceLens
python scripts/bootstrap.py --configure-git
.\.venv-tools\Scripts\python.exe scripts/doctor.py
.\.venv-tools\Scripts\python.exe scripts/check_repo.py
.\.venv-tools\Scripts\python.exe -m unittest discover -s tests -v
git diff --check
```

Không cần activate virtualenv hay thay ExecutionPolicy. Nếu `python` chưa trỏ
đúng Python 3.12, dùng đường dẫn interpreter đã cài. Bootstrap không dùng Python
Launcher `py`, không truy cập mạng và không cài pip/framework/SDK/GPU drivers.

## Setup macOS — Terminal

Cài Git và Python 3.12 theo môi trường của máy. Dùng clone riêng:

```sh
git clone git@github.com:OWNER/SpaceLens.git
cd SpaceLens
python3.12 scripts/bootstrap.py --configure-git
.venv-tools/bin/python scripts/doctor.py
.venv-tools/bin/python scripts/check_repo.py
.venv-tools/bin/python -m unittest discover -s tests -v
git diff --check
```

Các lệnh `python ...` trong tài liệu còn lại có thể thay bằng interpreter trong
`.venv-tools` của OS. Xcode/iOS signing/device deployment và Android/GPU toolchains
chưa được setup; chỉ chốt phiên bản sau survey. Chạy `MAC-001` và lưu kết quả thực
tế thay vì suy ra macOS đã hoạt động từ kiểm thử Windows.

## Config và dependencies

Bootstrap tạo `.venv-tools`, `.env` và `configs/local/<os>.toml` nếu chưa có;
chạy lại giữ nguyên file cục bộ. Không copy những file này giữa hai máy.
Infrastructure config dùng thứ tự base -> OS example -> local override ->
`SPACELENS_*` environment variables. `SPACELENS_PROFILE` chọn `windows`, `macos`
hoặc `shared`; `SPACELENS_DATA_DIR`, `SPACELENS_MODEL_DIR`,
`SPACELENS_ARTIFACT_DIR` ghi đè các cache paths. `.env` không tự động được load.
Nếu cần biến môi trường, export/set trong shell hoặc credential injection của
runtime đã được duyệt; không đưa API keys vào config được commit.

Dependencies runtime và lockfiles sẽ được tách theo component/OS sau survey.
Xem [environments](environments/README.md). Infrastructure dùng standard library,
không có third-party packages cần tải. Guard chặn file trên 5 MiB và các dạng
payload/credential phổ biến; đây là kiểm tra tránh commit nhầm, không thay thế
secret scanning. Nếu secret đã vào Git history, phải thu hồi/rotate credential
và xử lý lịch sử theo quy trình riêng.

## Mở session và bàn giao giữa hai máy

Agent phải đọc `AGENTS.md`, `PROJECT_CONTEXT.md`, `PROGRESS.md`, `TODO.md`,
`DECISIONS.md`, rồi handoff liên quan **trước khi làm việc**. Kiểm tra branch,
working tree và remote; claim task; làm trên branch riêng. Không cần lịch sử chat.

Khi hoàn thành hoặc dừng giữa task: cập nhật PROGRESS/TODO, context/ADR nếu đổi,
tạo handoff từ template, ghi lệnh và kết quả kiểm thử, blockers và next steps;
commit cùng thay đổi và push branch. Máy nhận fetch đúng commit/branch, đọc
handoff, bootstrap môi trường OS của mình rồi tiếp tục. Chỉ một máy được ghi vào
branch tại một thời điểm. Chi tiết và lệnh an toàn ở
[Git workflow](docs/GIT_WORKFLOW.md).

## Kết nối private GitHub lần đầu

Remote hiện tại là `https://github.com/khoidubai/SpaceLens.git`; initial commit
`bc55a57` đã tồn tại. Phần dưới dành cho một repository mới chưa publish.
Tạo hoặc cung cấp **private repository rỗng** (không tạo README tự động), xác thực
từng máy, kiểm tra toàn bộ diff và tạo initial commit nếu chưa có. Sau khi chọn
rõ file cần commit:

```sh
git config --local user.name "YOUR_NAME"
git config --local user.email "YOUR_GITHUB_EMAIL"
git status --short
git add AGENTS.md PROJECT_CONTEXT.md PROGRESS.md TODO.md DECISIONS.md README.md
git add .gitattributes .editorconfig .gitignore .env.example .python-version
git add .github .githooks apps services packages ml research environments configs
git add scripts tests manifests docs data/README.md models/README.md artifacts/README.md
git update-index --chmod=+x .githooks/pre-commit
python scripts/check_repo.py --staged
git diff --cached --check
git diff --cached --stat
git commit -m "chore(infra): bootstrap SpaceLens workflow"
git remote add origin git@github.com:OWNER/SpaceLens.git
git push -u origin main
```

Thay name/email và `OWNER`/repo name bằng giá trị thực tế; có thể dùng GitHub
noreply email. Không thay đổi identity đã được người dùng cấu hình trên máy.
Nếu remote đã có lịch sử, fetch/reconcile trước,
không force-push. Nếu đã có initial commit, bỏ qua bước commit. Repo private cần
cấu hình Actions, branch protection/rulesets và quyền truy cập riêng trên GitHub;
file workflow không tự bật các thiết lập đó. Sau run CI đầu tiên, chọn required
checks `infrastructure (windows-latest)`, `infrastructure (macos-latest)` và
`infrastructure (ubuntu-latest)` nếu gói/quyền cho phép. Giữ main qua PR, chặn
force push và yêu cầu review phù hợp. Chưa có run CI remote nào được xác nhận.

CI dùng [checkout](https://github.com/actions/checkout) và
[setup-python](https://github.com/actions/setup-python), chạy các kiểm tra
infrastructure trên ba OS; không kiểm tra app build, GPU, emulator hay iPhone.

## Datasets, weights và kết quả nghiên cứu

Đề xuất private object storage/lab server cho payloads bất biến; Git lưu manifest
có version, URI không chứa credential, size, SHA-256 và provenance. DVC và tracker
là lựa chọn cần đánh giá sau, chưa được cài hoặc kết nối. Xem
[artifact workflow](docs/ARTIFACTS.md), [manifest template](manifests/example.artifact.json)
và [experiment template](docs/templates/EXPERIMENT.md).

Bước kế tiếp: nối remote (`REMOTE-001`), kiểm tra máy Mac (`MAC-001`), thống nhất
artifact store (`ARTIFACT-001`) và thực hiện [technical survey](research/survey/README.md).
