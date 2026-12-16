from copy import deepcopy
from orchestration.state import SchedulingState
from scheduler.schedule_order import schedule_orders
from helpers.interpret import interpret_order
from helpers.negate import negotiate
def user_input_agent(state: SchedulingState):
    user_input = input("Enter order details: ")
    return {
        "user_input": user_input
    }
def interpretation_agent(state: SchedulingState):
    payload = interpret_order(state["user_input"])

    return {
        "orders": [o.model_dump() for o in payload.orders],
        "negotiation_round": 0
    }
def scheduler_agent(state: SchedulingState):
    result = schedule_orders(state["orders"])

    if result["feasible"]:
        return {
            "feasible": True,
            "schedule": result["schedule"],
            "reason": "All orders meet their deadlines without machine overlaps.",
            "proposal": {}
        }

    return {
        "feasible": False,
        "reason": result["reason"],
        "schedule": [],
        "proposal": {}
    }
def negotiation_agent(state: SchedulingState):
    proposal = negotiate(
        orders=state["orders"],
        infeasible_reason=state["reason"]
    )

    if proposal.get("updated_orders"):
        verification = schedule_orders(proposal["updated_orders"])
        if not verification["feasible"]:
            raise RuntimeError("Proposed deadline change failed scheduler verification")
        proposal["verified_feasible"] = True
        proposal["verified_schedule"] = verification["schedule"]

    return {
        "proposal": proposal,
        "negotiation_round": state["negotiation_round"] + 1
    }


def apply_suggested_change(state: SchedulingState):
    """Apply the reviewed structured proposal without calling the LLM again."""
    proposal = state.get("proposal", {})
    if not proposal.get("verified_feasible") or not proposal.get("updated_orders"):
        raise ValueError("No verified suggestion is available to apply.")
    updated_state = deepcopy(state)
    updated_state["orders"] = deepcopy(proposal["updated_orders"])
    updated_state.update(scheduler_agent(updated_state))
    if not updated_state["feasible"]:
        raise ValueError("The suggested change no longer produces a feasible schedule.")
    return updated_state


def user_update_agent(state: SchedulingState):
    MAX_ROUNDS = 3
    if state["negotiation_round"] >= MAX_ROUNDS:
        raise RuntimeError("Negotiation failed")

    updated_input = input(
        "Apply the changes suggested and enter updated order details: "
    )

    payload = interpret_order(updated_input)

    return {
        "user_input": updated_input,
        "orders": [o.model_dump() for o in payload.orders]
    }
