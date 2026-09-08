#!/usr/bin/env python3
"""Bounded Mission Control contracts over real, unrelated Git-bound projects."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agent_os_context_memory import ContextMemoryService
from agent_os_genesis import claim_basis_hash, confirmation_ref, content_hash
from control_center.mission_control import project_view, gate_info
from control_center.mission_text import status
from control_center.observation import ReadWindow, observe
from control_center.test_security_contracts import repository
from control_center.test_support import git


class MissionControlContracts(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='mission-control-contract-')
        self.addCleanup(self.temporary.cleanup)
        self.root, self.agents = repository(Path(self.temporary.name), 'unrelated-garden')
        binding_path = self.agents / 'project/project-binding.json'
        binding = json.loads(binding_path.read_text())
        binding['context_entrypoints'] = ['docs/roadmap.md', 'docs/context/current-status.md']
        self.write('.agents/project/project-binding.json', json.dumps(binding))
        self.write('docs/roadmap.md', self.roadmap())
        self.write('docs/context/current-status.md', '# Current\n\n## Current status\n\n- **Grow a community garden**\n  Build a welcoming place.\n\nNext action: Owner approves planting date.\n')
        self.write('docs/evolution/garden/phase-charter.md', 'Status: ACTIVE\n\nPurpose: Grow useful food together.\n\n## Execution graph\n\nO0 Prepare soil → E0 Plant seedlings → V0 Inspect harvest\n\n## Risks\n\n- Drought may delay planting.\n')
        self.write('docs/evolution/garden/decisions/team-lead-final-acceptance.md', 'Status: ACTIVE\n\n## Accepted scope\n\nAccepted O0 preparation only.\n\naccepted_local_verified_baseline=true\nrelease_published_or_deployed=false\n')
        git(self.root, 'add', '.')
        git(self.root, 'commit', '-qm', 'garden authority')
        self.service = ContextMemoryService(self.agents)
        initialized = self.service.plan_initialize()
        self.assertTrue(initialized.get('ok'), initialized)
        self.assertTrue(self.service.apply(initialized['plan']['plan_id'], True).get('ok'))
        git(self.root, 'add', '.')
        git(self.root, 'commit', '-qm', 'garden context')

    def write(self, path, value):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(value, encoding='utf8')

    def roadmap(self, statuses=('COMPLETED', 'ACTIVE', 'UNOPENED')):
        names = ('Listen to neighbours', 'Prepare shared garden', 'Celebrate harvest')
        blocks = ['# Community garden\n\n## Project journey\n']
        for index, state in enumerate(statuses):
            name = names[index] if index < len(names) else f'Garden milestone {index + 1}'
            blocks.append(f'### {name}\n\nStatus: {state}\n\nPurpose: Make the neighbourhood welcoming.\n\nWork:\n\n- Prepare materials.\n\nExit gate:\n\n- Neighbours approve the result.\n')
            if index == 1:
                blocks.append('[Charter](evolution/garden/phase-charter.md)\n[Decision](evolution/garden/decisions/team-lead-final-acceptance.md)\n')
        return '\n'.join(blocks)

    def view(self, selected=None):
        value = project_view(self.service, selected)
        self.assertTrue(value['ok'], value)
        return value

    def confirmed_mission(self):
        stamp = '2026-09-08T00:00:00Z'
        claim = {'claim_id': 'garden-mission', 'value': {'outcome': 'Neighbours grow healthy food together.'},
                 'authority': 'owner', 'confidence': 'confirmed', 'evidence': [], 'supersedes': [],
                 'created_at': stamp, 'updated_at': stamp}
        genesis = {'project_id': 'fixture-project', 'document_id': 'garden-genesis', 'revision': 1,
                   'claims': {'desired_outcome': [claim]}}
        basis = claim_basis_hash(genesis, 'desired_outcome', claim)
        receipt = {'schema_version': 1, 'receipt_id': 'garden-confirmation', 'project_id': 'fixture-project',
                   'document_id': 'garden-genesis', 'issued_for_revision': 1, 'confirmed_by_role': 'owner',
                   'confirmed_at': stamp, 'plan_sha256': 'a' * 64, 'raw_conversation_stored': False,
                   'claim_bindings': [{'slot': 'desired_outcome', 'claim_id': 'garden-mission', 'basis_sha256': basis}]}
        receipt['content_sha256'] = content_hash(receipt)
        raw = json.dumps(receipt)
        ref = confirmation_ref('garden-confirmation')
        self.write(ref, raw)
        claim['confirmation'] = {'event_id': 'garden-confirmation', 'receipt_ref': ref,
                                 'basis_sha256': basis, 'receipt_sha256': hashlib.sha256(raw.encode()).hexdigest()}
        self.write('.agents/project/genesis.json', json.dumps(genesis))
        return genesis

    def test_generic_long_roadmap_and_finite_limit(self):
        self.write('docs/roadmap.md', self.roadmap(('COMPLETED', 'ACTIVE') + ('UNOPENED',) * 38))
        view = self.view()
        self.assertEqual((len(view['stages']), view['position']), (40, '1'))
        self.assertNotIn('AOS', json.dumps(view['stages']))
        self.write('docs/roadmap.md', self.roadmap(('COMPLETED', 'ACTIVE') + ('UNOPENED',) * 53))
        self.assertEqual(len(self.view()['stages']), 50)

    def test_empty_tasks_preserve_project_continuity(self):
        view = self.view()
        self.assertEqual(view['tasks'], [])
        self.assertTrue(view['tasks_available'])
        self.assertEqual(view['owner_action'], 'unknown')
        self.assertEqual(len(view['phase']['plan']), 3)
        self.assertIn('planting date', view['next'])
        self.assertIsNotNone(view['later'])

    def test_own_stage_state_precedes_successor_reference(self):
        for label in ["NOT ACCEPTED", "Not completed", "chưa hoàn tất"]:
            self.assertEqual(status(label), "unknown")
        self.write('docs/roadmap.md', self.roadmap(('ACCEPTED / CLOSED; next stage UNOPENED', 'ACTIVE', 'UNOPENED')))
        self.assertEqual([s['state'] for s in self.view()['stages']], ['completed', 'current', 'unopened'])

    def test_multiple_current_stages_have_no_single_position(self):
        self.write('docs/roadmap.md', self.roadmap(('ACTIVE', 'ACTIVE', 'UNOPENED')))
        self.assertIsNone(self.view()['position'])

    def test_conflicting_charter_is_ambiguous(self):
        self.write('docs/evolution/garden/phase-charter.md', 'Status: UNOPENED\n')
        view = self.view()
        self.assertEqual(view['stages'][1]['state'], 'ambiguous')
        self.assertIsNone(view['position'])
        self.assertIsNone(view['later'])

    def test_missing_and_foreign_mission_are_unavailable(self):
        self.assertIsNone(self.view()['project']['mission'])
        genesis = self.confirmed_mission()
        genesis['project_id'] = 'another-project'
        self.write('.agents/project/genesis.json', json.dumps(genesis))
        self.assertIsNone(self.view()['project']['mission'])

    def test_mission_requires_matching_confirmation_bytes(self):
        self.confirmed_mission()
        self.assertEqual(self.view()['project']['mission'], 'Neighbours grow healthy food together.')
        self.write(confirmation_ref('garden-confirmation'), '{}')
        self.assertIsNone(self.view()['project']['mission'])

    def test_unsafe_narrative_fields_fail_closed(self):
        for unsafe in ('secret = never-expose-me', '/Users/someone/private-notes', 'person@example.invalid', 'https://private.invalid'):
            self.write('docs/roadmap.md', self.roadmap().replace('Make the neighbourhood welcoming.', unsafe))
            view = self.view()
            self.assertNotIn(unsafe, json.dumps(view))

    def test_machine_details_not_in_owner_narrative(self):
        self.write('docs/context/current-status.md', '# Current\n\n## Current status\n\n- **Planting STATUS_PENDING docs/internal.md abcdef0123456789**\n\nNext action: Owner reviews `opaque-id`.\n')
        view = self.view()
        self.assertEqual(view['initiative'], 'Planting')
        self.assertNotIn('opaque-id', view['next'])

    def test_path_traversal_links_and_selectors_do_not_authorize_reads(self):
        self.write('docs/roadmap.md', self.roadmap().replace('evolution/garden/phase-charter.md', '../../outside/phase-charter.md'))
        view = self.view()
        self.assertFalse(any('outside' in r['path'] for r in view['diagnostics']['source_refs']))
        self.assertFalse(project_view(self.service, '../../outside')['ok'])

    def test_symlink_source_fails_closed(self):
        path = self.root / 'docs/evolution/garden/phase-charter.md'
        path.unlink()
        path.symlink_to(self.root / 'marker.txt')
        view = project_view(self.service)
        self.assertFalse(view['ok'])
        self.assertEqual(view['stages'], [])

    def test_cross_phase_decision_fails_closed(self):
        self.write('docs/roadmap.md', self.roadmap().replace('garden/decisions/', 'another/decisions/'))
        self.assertFalse(project_view(self.service)['ok'])

    def test_undeclared_authority_fails_closed(self):
        path = self.agents / 'project/project-binding.json'
        binding = json.loads(path.read_text())
        binding['context_entrypoints'] = []
        self.write('.agents/project/project-binding.json', json.dumps(binding))
        self.assertFalse(project_view(self.service)['ok'])

    def test_source_size_budget_fails_closed(self):
        self.write('docs/roadmap.md', self.roadmap() + 'x' * (193 * 1024))
        self.assertFalse(project_view(self.service)['ok'])

    def test_changed_source_drops_all_success_narratives(self):
        with patch.object(ReadWindow, 'changed', return_value=True):
            value = project_view(self.service)
        self.assertFalse(value['ok'])
        self.assertEqual(value['data_quality'], 'refresh')
        self.assertFalse(any(value.get(k) for k in ('project', 'recent', 'later', 'initiative', 'next')))

    def test_read_never_mutates_files(self):
        def snapshot():
            return {str(p.relative_to(self.root)): hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in self.root.rglob('*') if p.is_file() and '.git' not in p.relative_to(self.root).parts}
        before = snapshot()
        for stage in ('0', '1', '2'):
            self.view(stage)
        self.assertEqual(before, snapshot())

    def test_plan_completion_uses_exact_accepted_ids(self):
        plan = self.view()['phase']['plan']
        self.assertEqual([(p['key'], p['state']) for p in plan], [('O0', 'completed'), ('E0', 'planned'), ('V0', 'planned')])

    def test_owner_decision_requires_explicit_disposition(self):
        self.assertEqual(gate_info("Owner action: NO\nOwner action: YES — approve launch")["owner_action"], "unknown")
        for source, expected in (('NO', 'no'), ('YES', 'yes'), ('UNKNOWN', 'unknown')):
            self.write('docs/context/current-status.md', f'# Current\n\n## Current status\n\n- **Planting preparation**\n\nOwner action: {source}\n\nNext action: Team Lead reviews planting.\n')
            view = self.view()
            self.assertEqual(view['owner_action'], expected)
            self.assertEqual(view['waiting_on'], 'team-lead')

    def test_local_evidence_does_not_promote_release_or_field(self):
        view = self.view()
        self.assertEqual(view['phase']['evidence'], ['local'])
        self.assertEqual(view['phase']['blockers'], [])
        self.assertFalse(view['mutation_authority'])

    def test_task_metadata_rebound_after_validation_is_not_trusted(self):
        claim = self.service.plan_claim_task({'id': 'planting', 'title': 'Plant seedlings',
                                             'owner': 'gardener', 'scope': ['marker.txt'], 'evidence': []})
        self.assertTrue(claim.get('ok'), claim)
        self.assertTrue(self.service.apply(claim['plan']['plan_id'], True).get('ok'))
        clean = self.view()
        self.assertEqual(clean['tasks'][0]['title'], 'Plant seedlings')
        self.assertEqual(clean['tasks'][0]['liveness'], 'unknown')

        path = '.agents/project/context/active-tasks.json'
        original = (self.root / path).read_text()
        for rebound_project in ('fixture-project', 'foreign-project'):
            self.write(path, original)

            def rebound(service):
                observation = observe(service)
                self.assertTrue(observation.get('known'))
                ledger = json.loads(original)
                ledger['project_id'] = rebound_project
                ledger['tasks'][0]['title'] = 'Rebound unvalidated objective'
                self.write(path, json.dumps(ledger))
                return observation

            with patch('control_center.mission_control.observe', side_effect=rebound):
                view = project_view(self.service)
            self.assertEqual(view['tasks'], [])
            self.assertFalse(view.get('tasks_available'))
            self.assertNotIn('Rebound unvalidated', json.dumps(view))


if __name__ == '__main__':
    unittest.main(verbosity=2)
