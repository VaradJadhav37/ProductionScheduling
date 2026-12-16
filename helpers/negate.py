from collections import defaultdict


def deadlines_feasible(orders):
    """Exact check for independent machines and jobs available at time 0."""
    machines = defaultdict(list)
    for order in orders:
        machines[order['machine_required']].append(order)
    for jobs in machines.values():
        elapsed = 0
        for order in sorted(jobs, key=lambda job: job['deadline']):
            elapsed += order['processing_time']
            if elapsed > order['deadline']:
                return False
    return True


def negotiate(orders, infeasible_reason):
    """Minimize a single deadline extension; ties prefer lower priority."""
    if deadlines_feasible(orders):
        return {}
    candidates = []
    for index, order in enumerate(orders):
        original = order['deadline']
        upper = sum(job['processing_time'] for job in orders
                    if job['machine_required'] == order['machine_required'])
        if upper <= original:
            continue

        def changed(deadline):
            return [{**job, 'deadline': deadline} if i == index else dict(job)
                    for i, job in enumerate(orders)]

        if not deadlines_feasible(changed(upper)):
            continue
        lower = original + 1
        while lower < upper:
            middle = (lower + upper) // 2
            if deadlines_feasible(changed(middle)):
                upper = middle
            else:
                lower = middle + 1
        candidates.append((lower - original, order['priority'], index, lower))

    if not candidates:
        return {
            'infeasibility_reason': infeasible_reason,
            'proposed_change': None,
            'explanation': (
                'No single deadline extension can make all orders feasible. '
                'Multiple deadlines must change; reducing priority cannot '
                'resolve a hard capacity violation.'
            ),
            'verified_feasible': False,
        }

    extension, _, index, deadline = min(candidates)
    order = orders[index]
    machine_jobs = [job for job in orders
                    if job['machine_required'] == order['machine_required']]
    workload = sum(job['processing_time'] for job in machine_jobs)
    return {
        'infeasibility_reason': infeasible_reason,
        'proposed_change': {
            'type': 'deadline_extension',
            'order_id': order['order_id'],
            'old_deadline': order['deadline'],
            'new_deadline': deadline,
            'extension_hours': extension,
        },
        'explanation': (
            f"{order['machine_required']} has {workload} hours of work across "
            f"{len(machine_jobs)} orders. Extend order {order['order_id']}'s "
            f"deadline from {order['deadline']} to {deadline} hours. "
            'This is the smallest single deadline extension that makes all '
            'orders feasible; ties prefer a lower-priority order.'
        ),
        'updated_orders': [
            {**job, 'deadline': deadline} if i == index else dict(job)
            for i, job in enumerate(orders)
        ],
    }
