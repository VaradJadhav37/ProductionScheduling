import itertools
import random
import unittest
from helpers.negate import deadlines_feasible, negotiate


def order(name, duration, deadline, priority=3, machine='CNC Lathe'):
    return dict(order_id=name, processing_time=duration, deadline=deadline,
                priority=priority, machine_required=machine)


def exhaustive_feasible(orders):
    for machine in {o['machine_required'] for o in orders}:
        jobs = [o for o in orders if o['machine_required'] == machine]
        def meets_deadlines(sequence):
            elapsed = 0
            for job in sequence:
                elapsed += job['processing_time']
                if elapsed > job['deadline']:
                    return False
            return True
        if not any(meets_deadlines(p) for p in itertools.permutations(jobs)):
            return False
    return True


class NegotiationTests(unittest.TestCase):
    def test_reported_bug(self):
        orders = [order('A', 6, 8, 5), order('B', 5, 8, 3)]
        proposal = negotiate(orders, 'Capacity violation')
        self.assertEqual(proposal['proposed_change']['order_id'], 'B')
        self.assertEqual(proposal['proposed_change']['new_deadline'], 11)
        self.assertTrue(exhaustive_feasible(proposal['updated_orders']))
        self.assertEqual(orders[1]['deadline'], 8)
        self.assertFalse(exhaustive_feasible([order('A', 6, 9, 5), orders[1]]))

    def test_multiple_conflicting_machines(self):
        orders = [order('A', 6, 5), order('B', 6, 5, machine='3D Printer')]
        proposal = negotiate(orders, 'Capacity violation')
        self.assertIsNone(proposal['proposed_change'])
        self.assertFalse(proposal['verified_feasible'])

    def test_already_feasible(self):
        self.assertEqual(negotiate([order('A', 6, 8)], ''), {})

    def test_minimality_against_exhaustive_schedules(self):
        rng = random.Random(37)
        for case in range(150):
            orders = [order(str(i), rng.randint(1, 5), rng.randint(1, 12),
                            rng.randint(1, 5), rng.choice(['CNC Lathe', '3D Printer']))
                      for i in range(rng.randint(1, 4))]
            with self.subTest(case=case):
                feasible = exhaustive_feasible(orders)
                self.assertEqual(deadlines_feasible(orders), feasible)
                proposal = negotiate(orders, 'Capacity violation')
                if feasible:
                    self.assertEqual(proposal, {})
                    continue
                candidates = []
                for i, job in enumerate(orders):
                    for deadline in range(job['deadline'] + 1, 21):
                        changed = [dict(o) for o in orders]
                        changed[i]['deadline'] = deadline
                        if exhaustive_feasible(changed):
                            candidates.append((deadline-job['deadline'], job['priority'], i, deadline))
                            break
                if not candidates:
                    self.assertIsNone(proposal['proposed_change'])
                else:
                    delta, _, index, deadline = min(candidates)
                    change = proposal['proposed_change']
                    self.assertEqual((change['extension_hours'], change['order_id'], change['new_deadline']),
                                     (delta, orders[index]['order_id'], deadline))
                    self.assertTrue(exhaustive_feasible(proposal['updated_orders']))


if __name__ == '__main__':
    unittest.main()
