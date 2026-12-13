"""Conservative proposals from actual reconstruction; never promote a bbox to a room."""
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re
import uuid
from typing import Literal

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field
from .storage import read_json, write_json, SAMPLE_ID

ROLES = {'unassigned', 'ignore', 'left', 'right', 'front', 'back', 'floor', 'ceiling'}
PAIRS = {'width': ('left', 'right'), 'length': ('front', 'back'), 'height': ('floor', 'ceiling')}
KEY = re.compile(r'^[a-f0-9]{32}$')


def now():
    return datetime.now(timezone.utc).isoformat()


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def build_proposal(result, reference_images):
    """Adapt existing fitted evidence; preserve unknown extents/semantics/scale."""
    room, planes = result['room'], []
    for category, candidates in room.get('surfaces', {}).items():
        for item in candidates:
            equation = item.get('plane_equation', [])
            if len(equation) != 4 or not all(math.isfinite(v) for v in equation):
                continue
            norm = math.sqrt(sum(v * v for v in equation[:3]))
            if norm < 1e-8:
                continue
            envelope = item.get('envelope_vertices_m', [])
            if not all(len(p) == 3 and all(math.isfinite(v) for v in p) for p in envelope):
                envelope = []
            planes.append({'id': item['id'], 'geometric_category': category,
                'classification': item.get('classification'), 'semantic_label_verified': False,
                'plane_equation_cv': [v / norm for v in equation],
                'support_count': item.get('sampled_inlier_count'),
                'median_residual_model_units': item.get('median_residual_m'),
                'support_bounds_cv': item.get('support_bounds_m'),
                'inferred_envelope_gltf': [[p[0], -p[1], -p[2]] for p in envelope],
                'support_source': 'visible_model_predicted_points_not_sensor_measurements',
                'envelope_source': 'inferred_convex_envelope_may_span_holes_not_observed_fill'})
    mode = result.get('mode', 'quick')
    return {'schema_version': 'spacelens.room-proposal/1.0', 'id': uuid.uuid4().hex, 'created_at': now(),
        'source': {'run_id': result['id'], 'mode': mode, 'model_id': result.get('model_id', 'mapanything' if mode == 'multi' else 'moge2'),
            'scale': result.get('scale', 'learned_metric_uncalibrated'), 'metric_accuracy_verified': False,
            'raw_room_sha256': hashlib.sha256(json.dumps(room, sort_keys=True).encode()).hexdigest(),
            'source_coordinate_system': room.get('coordinate_system'), 'viewer_transform': 'CV_to_glTF_diag(1,-1,-1)',
            'up_vector': room.get('estimation', {}).get('up_vector'), 'up_source': room.get('estimation', {}).get('up_source', 'unknown')},
        'planes': planes, 'dimensions': {key: {'value': None, 'source': 'unknown', 'reason': 'Opposing room boundaries and reference scale are not verified'} for key in PAIRS},
        'wall_thickness': {'value': None, 'source': 'unknown'},
        'openings': [], 'columns': [], 'reference_images': reference_images,
        'capabilities': {'plane_candidates': True, 'automatic_room_dimensions_verified': False,
            'door_window_column_detection': False, 'hidden_surface_completion': False},
        'limitations': ['Plane candidates may include furniture or duplicate fragments of one surface',
            'Convex envelopes are inferred outlines, not measured surface fill',
            'Parallel plane distance alone does not establish opposing room boundaries',
            'Scale is model-predicted and uncalibrated; relative models do not supply meters',
            'Doors, windows and columns must be added manually in editor1A',
            'A complete rectangular shell is user-approved, not an observed room']}


def assignments_for(proposal, assignments):
    ids = {plane['id'] for plane in proposal['planes']}
    if set(assignments) - ids or any(role not in ROLES for role in assignments.values()):
        raise ValueError('Invalid plane assignment')
    used = [role for role in assignments.values() if role not in {'unassigned', 'ignore'}]
    if len(set(used)) != len(used):
        raise ValueError('Assign each room boundary to at most one candidate')
    return {role: next(p for p in proposal['planes'] if p['id'] == key)
            for key, role in assignments.items() if role not in {'unassigned', 'ignore'}}


def suggestions(proposal, assignments):
    roles = assignments_for(proposal, assignments)
    output = {}
    for dimension, pair in PAIRS.items():
        entry = {'value': None, 'source': 'unknown', 'plane_ids': [], 'reason': 'Assign two opposing room boundaries first'}
        if proposal['source']['scale'] == 'relative_arbitrary':
            entry['reason'] = 'Relative scale cannot be interpreted as meters; enter a measured dimension'
        elif all(role in roles for role in pair):
            a, b = [roles[role] for role in pair]
            dot = sum(x * y for x, y in zip(a['plane_equation_cv'][:3], b['plane_equation_cv'][:3]))
            distance = abs(a['plane_equation_cv'][3] - (1 if dot >= 0 else -1) * b['plane_equation_cv'][3])
            maximum = 10 if dimension == 'height' else 50
            if abs(dot) < .99:
                entry['reason'] = 'Chosen boundaries are not sufficiently parallel'
            elif not .5 <= distance <= maximum:
                entry['reason'] = 'Separation outside editor limits; may be duplicate surface fragments'
            else:
                entry = {'value': distance, 'source': 'unverified_parallel_plane_separation', 'plane_ids': [a['id'], b['id']],
                         'reason': 'Requires explicit opposing-boundary assignment and uncalibrated-scale acceptance'}
        output[dimension] = entry
    return output


class Scan(BaseModel):
    model_config = ConfigDict(extra='forbid')
    input_ids: list[str] = Field(min_length=1, max_length=4)
    mode: Literal['quick', 'multi'] = 'quick'
    same_scene: bool = False
    assume_upright: bool = False
    case_id: str | None = None


class ProposalInput(BaseModel):
    model_config = ConfigDict(extra='forbid')
    run_id: str


class AssignmentInput(BaseModel):
    model_config = ConfigDict(extra='forbid')
    assignments: dict[str, str] = Field(default_factory=dict)


class Dimension(BaseModel):
    model_config = ConfigDict(extra='forbid')
    value: float | None = None
    source: Literal['unknown', 'user_entered', 'accepted_plane_separation'] = 'unknown'


class ReviewInput(AssignmentInput):
    name: str = Field(default='Reviewed room', max_length=100)
    dimensions: dict[str, Dimension]
    wall_thickness: float | None = None
    confirm_rectangular_shell: bool = False
    accept_uncalibrated_scale: bool = False


def reviewed_document(proposal, body):
    estimates = suggestions(proposal, body.assignments)
    if not body.confirm_rectangular_shell:
        raise ValueError('Confirm the rectangular shell and review all dimensions first')
    if set(body.dimensions) != set(PAIRS):
        raise ValueError('Enter width, length and height; unknown values cannot become a complete room')
    room, audit = {'name': body.name.strip()}, {}
    for key, field in body.dimensions.items():
        maximum = 10 if key == 'height' else 50
        if field.value is None or not math.isfinite(field.value) or not .5 <= field.value <= maximum:
            raise ValueError('Missing/invalid dimension: ' + key)
        if field.source == 'unknown':
            raise ValueError('Choose an explicit source for ' + key)
        if field.source == 'accepted_plane_separation':
            estimate = estimates[key]
            if not body.accept_uncalibrated_scale or estimate['value'] is None or abs(field.value - estimate['value']) > 1e-5:
                raise ValueError('Plane estimate requires matching evidence and explicit uncalibrated-scale acceptance')
        room[key] = field.value
        audit[key] = {'value': field.value, 'source': field.source,
                     'plane_ids': estimates[key]['plane_ids'] if field.source == 'accepted_plane_separation' else []}
    thickness = body.wall_thickness
    if thickness is None or not math.isfinite(thickness) or not .05 <= thickness <= .5:
        raise ValueError('Enter wall thickness (0.05–0.5m); it is not determined from these images')
    room['wall_thickness'] = thickness
    timestamp = now()
    return {'schema_version': 'spacelens.parametric-room/1.0', 'units': 'm', 'coordinate_system': 'right-handed-y-up',
        'origin': 'interior-front-left-floor', 'room': room, 'elements': [], 'reference_images': proposal['reference_images'],
        'created_at': timestamp, 'updated_at': timestamp,
        'provenance': {'mode': 'manual_phase_1a', 'dimensions_source': 'user_defined', 'shape': 'rectangular_assumption', 'observation_status': 'not_verified_from_images'},
        'reconstruction_proposal': {'proposal_id': proposal['id'], 'source_run_id': proposal['source']['run_id'],
            'source': proposal['source'], 'dimension_decisions': audit, 'user_plane_assignments': body.assignments,
            'wall_thickness_source': 'user_entered', 'rectangular_shell_approved_by_user': True,
            'hidden_boundaries': 'user_approved_rectangular_completion_not_observed',
            'source_planes': proposal['planes'], 'raw_reconstruction_alignment_to_editor': 'not_established',
            'metric_accuracy_verified': False}}


def mount(app, root, store, resolve_result, submit_scan):
    directory = Path(root) / 'artifacts/phase1b'
    directory.mkdir(parents=True, exist_ok=True)

    def location(kind, key):
        if not KEY.fullmatch(key):
            raise HTTPException(404, 'Unknown Phase1B record')
        path = directory / kind / key / 'record.json'
        if not path.is_file():
            raise HTTPException(404, 'Unknown Phase1B record')
        return path

    @app.post('/api/phase1b/jobs', status_code=202)
    def scan(body: Scan):
        try:
            hashes = [digest(store.input(key)['path']) for key in body.input_ids]
        except (ValueError, OSError):
            raise HTTPException(404, 'Input image not found')
        if len(set(hashes)) != len(hashes):
            raise HTTPException(422, 'Use distinct photos; duplicate files are not additional viewpoints')
        return submit_scan(body.model_dump())

    @app.post('/api/phase1b/proposals', status_code=201)
    def create(body: ProposalInput):
        result = resolve_result(body.run_id)
        references = []
        for view in result.get('views') or [{'input_id': SAMPLE_ID}]:
            image = store.input(view['input_id']); path = image['path']; sha = digest(path)
            if any(item['sha256'] == sha for item in references):
                continue
            references.append({'name': path.name, 'sha256': sha, 'size_bytes': path.stat().st_size,
                'mime_type': 'image/png' if path.suffix.lower() == '.png' else 'image/jpeg'})
        proposal = build_proposal(result, references)
        folder = directory / 'proposals' / proposal['id']; folder.mkdir(parents=True)
        write_json(folder / 'record.json', proposal)
        return proposal

    @app.get('/api/phase1b/proposals')
    def history():
        return sorted([{'id': data['id'], 'created_at': data['created_at'], 'source': data['source'], 'plane_count': len(data['planes'])}
                       for path in (directory / 'proposals').glob('*/record.json') if (data := read_json(path))], key=lambda item: item['created_at'], reverse=True)

    @app.get('/api/phase1b/proposals/{key}')
    def get(key: str):
        return read_json(location('proposals', key))

    @app.post('/api/phase1b/proposals/{key}/suggestions')
    def suggest(key: str, body: AssignmentInput):
        try:
            return suggestions(get(key), body.assignments)
        except ValueError as error:
            raise HTTPException(422, str(error))

    @app.post('/api/phase1b/proposals/{key}/reviews', status_code=201)
    def review(key: str, body: ReviewInput):
        try:
            document = reviewed_document(get(key), body)
        except ValueError as error:
            raise HTTPException(422, str(error))
        review_id = uuid.uuid4().hex
        document['reconstruction_proposal']['review_id'] = review_id
        record = {'id': review_id, 'proposal_id': key, 'created_at': now(), 'editor_document': document,
                  'review': body.model_dump(), 'editor_url': f'/room-editor?review={review_id}'}
        folder = directory / 'reviews' / review_id; folder.mkdir(parents=True)
        write_json(folder / 'record.json', record)
        return record

    @app.get('/api/phase1b/reviews/{key}')
    def get_review(key: str):
        return read_json(location('reviews', key))
