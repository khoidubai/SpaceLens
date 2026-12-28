# Small local VLM feasibility

Owner authorizes integration of a small VLM for optional background descriptions.
Selected official HuggingFaceTB/SmolVLM-256M-Instruct,Apache2,256M parameters;
https://huggingface.co/HuggingFaceTB/SmolVLM-256M-Instruct
Pinned d039ab0d4b9311b617e8ffec1d06c8464364aeb3. Official Transformers integration,
no remote-code requirement. Existing isolated defurnishing runtime already has
Torch2.7.1+cu128,Transformers4.57.3 and vision dependencies;no environment changes.
Official model card describes image/text inference and reduced visual token count.
Publisher memory claims are not laptop measurements. This task measures512px,
BF16,eager,three greedy32token questions separately from SD. No training or hosted provider.

Prepare downloads only native safetensors/tokenizer/processor/config,not ONNX.
Publisher LFS hash is checked;other files pinned and locally hashed. Original
HTTP downloader stalled;bounded range downloads with unique cache keys retained
completed parts and verify the full publisher hash before use.

The union bounding box is expanded by75%of its longest side and clamped to
the actual image for context. No masked background is fabricated. A small VLM can hallucinate or
ignore instructions:display its output as an editable hypothesis,never measured
hidden room structure. Visible text in photos is untrusted scene content.
No quality/accuracy gain claimed without a same-mask/seed comparison and reference.

Final conditioning uses three simple VQA questions (wall color,floor,lighting). Answers without the requested surface keyword or mentioning furniture are excluded from the adoption draft;all raw answers remain local. This conservative filter is not a semantic accuracy guarantee. The public Desk draft retains wall color;floor/lighting answers are unsuitable. Initial red-box/free-caption trials are retained and not represented as final quality successes.
