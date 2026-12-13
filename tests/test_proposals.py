"""Proposal protocol tests use labeled geometry fixtures, never mock AI results."""
import copy
import importlib.util
from pathlib import Path
import unittest

HAS_API = importlib.util.find_spec('fastapi') is not None
if HAS_API:
    from services.api.visual_demo.proposals import build_proposal, suggestions, reviewed_document, ReviewInput


def evidence():
    # Explicit test planes in model coordinates, not a reconstruction benchmark.
    planes = [{'id': 'p0', 'plane_equation': [1, 0, 0, 0]}, {'id': 'p1', 'plane_equation': [-1, 0, 0, 5]},
              {'id': 'p2', 'plane_equation': [0, 1, 0, 1.5]}, {'id': 'p3', 'plane_equation': [0, -1, 0, 1.5]}]
    for plane in planes:
        plane.update(envelope_vertices_m=[[1, 2, 3], [2, 2, 3], [1, 3, 3]], sampled_inlier_count=50, median_residual_m=.01)
    return {'id': 'protocol-fixture', 'mode': 'multi', 'room': {'surfaces': {'unclassified': planes},
            'estimated_room_dimensions_m': {'width': None, 'depth': None, 'height': None}}}


def review_body():
    return ReviewInput(name='Protocol fixture', assignments={},
        dimensions={key: {'value': value, 'source': 'user_entered'} for key, value in [('width', 5), ('length', 4), ('height', 3)]},
        wall_thickness=.15, confirm_rectangular_shell=True)


@unittest.skipUnless(HAS_API, 'API environment required')
class ProposalTests(unittest.TestCase):
    def test_unknown_dimensions_and_semantics_are_never_filled_from_bounds(self):
        source = evidence(); before = copy.deepcopy(source); proposal = build_proposal(source, [])
        self.assertTrue(all(value['value'] is None for value in proposal['dimensions'].values()))
        self.assertIsNone(proposal['wall_thickness']['value'])
        self.assertEqual(proposal['openings'], []); self.assertEqual(proposal['columns'], [])
        self.assertFalse(proposal['planes'][0]['semantic_label_verified'])
        self.assertEqual(proposal['planes'][0]['inferred_envelope_gltf'][0], [1, -2, -3])
        self.assertEqual(source, before)
        if importlib.util.find_spec('jsonschema'):
            import json, jsonschema
            schema = Path(__file__).resolve().parents[1] / 'packages/contracts/room-proposal.schema.json'
            jsonschema.validate(proposal, json.loads(schema.read_text()))

    def test_pair_estimates_need_assignments_and_relative_scale_is_not_meters(self):
        proposal = build_proposal(evidence(), [])
        self.assertIsNone(suggestions(proposal, {})['width']['value'])
        result = suggestions(proposal, {'p0': 'left', 'p1': 'right', 'p2': 'floor', 'p3': 'ceiling'})
        self.assertEqual(result['width']['value'], 5)
        self.assertEqual(result['height']['value'], 3)
        self.assertIsNone(result['length']['value'])
        proposal['source']['scale'] = 'relative_arbitrary'
        self.assertIsNone(suggestions(proposal, {'p0': 'left', 'p1': 'right'})['width']['value'])

    def test_duplicate_fragments_nonparallel_and_invalid_roles_rejected(self):
        proposal = build_proposal(evidence(), [])
        with self.assertRaises(ValueError): suggestions(proposal, {'p0': 'left', 'p1': 'left'})
        with self.assertRaises(ValueError): suggestions(proposal, {'missing': 'left'})
        self.assertIsNone(suggestions(proposal, {'p0': 'left', 'p2': 'right'})['width']['value'])
        proposal['planes'][1]['plane_equation_cv'] = [1, 0, 0, .05]
        self.assertIsNone(suggestions(proposal, {'p0': 'left', 'p1': 'right'})['width']['value'])

    def test_incomplete_review_cannot_synthesize_missing_dimensions(self):
        proposal = build_proposal(evidence(), [])
        body = review_body(); body.dimensions['width'].value = None
        with self.assertRaises(ValueError): reviewed_document(proposal, body)
        body = review_body(); body.wall_thickness = None
        with self.assertRaises(ValueError): reviewed_document(proposal, body)
        body = review_body(); body.confirm_rectangular_shell = False
        with self.assertRaises(ValueError): reviewed_document(proposal, body)

    def test_accepted_estimate_requires_scale_acknowledgment_and_matches_evidence(self):
        proposal = build_proposal(evidence(), []); body = review_body()
        body.assignments = {'p0': 'left', 'p1': 'right'}
        body.dimensions['width'].source = 'accepted_plane_separation'
        with self.assertRaises(ValueError): reviewed_document(proposal, body)
        body.accept_uncalibrated_scale = True
        self.assertEqual(reviewed_document(proposal, body)['room']['width'], 5)
        body.dimensions['width'].value = 4
        with self.assertRaises(ValueError): reviewed_document(proposal, body)

    def test_reviewed_document_keeps_evidence_and_user_completion_separate(self):
        proposal = build_proposal(evidence(), []); before = copy.deepcopy(proposal)
        document = reviewed_document(proposal, review_body())
        self.assertEqual(document['room']['width'], 5)
        audit = document['reconstruction_proposal']
        self.assertFalse(audit['metric_accuracy_verified'])
        self.assertEqual(audit['dimension_decisions']['width']['source'], 'user_entered')
        self.assertEqual(audit['raw_reconstruction_alignment_to_editor'], 'not_established')
        self.assertIn('not_observed', audit['hidden_boundaries'])
        self.assertEqual(proposal, before)
        if importlib.util.find_spec('jsonschema'):
            import json, jsonschema
            schema = Path(__file__).resolve().parents[1] / 'packages/contracts/parametric-room.schema.json'
            jsonschema.validate(document, json.loads(schema.read_text()))


if __name__ == '__main__':
    unittest.main()
