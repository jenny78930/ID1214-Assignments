"""
Example 2: BDI Agent (Belief-Desire-Intention)
================================================
The gold standard for deliberative agents.
- Beliefs: What the agent knows about the world
- Desires: What the agent wants to achieve
- Intentions: What the agent has committed to doing

Run: python examples/02_bdi_agent.py
"""
class ChargeStation:
    def __init__(self):
        self.owner = None

    @property
    def is_free(self):
        return self.owner is None

    def acquire(self, agent):
        if self.is_free:
            self.owner = agent
            return True
        return False

    def release(self, agent):
        if self.owner is agent:
            self.owner = None

class BDIAgent:
    """A Belief-Desire-Intention agent that reasons about goals and plans."""

    def __init__(self, name: str, station: ChargeStation):
        self.name = name
        self.beliefs = {}          # Current knowledge about the world
        self.desires = []          # Goals the agent wants to achieve
        self.intentions = []       # Plans the agent is committed to
        self.plan_library = {}     # Available plans indexed by goal
        self.battery_level = 60    # Battery level 
        self.is_charging = False
        self.station = station

    def update_beliefs(self, percepts: dict):
        """Update beliefs from new percepts."""
        self.beliefs.update(percepts)
        if (self.battery_level <= 20):
            self.beliefs["battery_low"] = True

        elif (self.battery_level > 20 and self.is_charging == False):
            self.beliefs["battery_low"] = False
        print(f"  [{self.name}] Beliefs updated: {self.beliefs}")

    def add_desire(self, goal: str, priority: int = 1):
        """Add a new desire/goal."""
        self.desires.append({"goal": goal, "priority": priority})
        self.desires.sort(key=lambda d: d["priority"], reverse=True)

    def register_plan(self, goal: str, preconditions: dict, actions: list):
        """Register a plan in the plan library."""
        if goal not in self.plan_library:
            self.plan_library[goal] = []
        self.plan_library[goal].append({"preconditions": preconditions, "actions": actions})

    def deliberate(self):
        """Select intentions from desires based on current beliefs."""
        self.intentions = []
        for desire in self.desires:
            goal = desire["goal"]
            if goal in self.plan_library:
                for plan in self.plan_library[goal]:
                    if self._check_preconditions(plan["preconditions"]):
                        self.intentions.append({"goal": goal, "actions": plan["actions"]})
                        print(f"  [{self.name}] Intending: {goal} ({len(plan['actions'])} actions)")
                        break

    def _check_preconditions(self, preconditions: dict) -> bool:
        """Check if preconditions are met by current beliefs."""
        for key, value in preconditions.items():
            if self.beliefs.get(key) != value:
                return False
        return True

    def execute(self):
        """Execute current intentions."""
        for intention in self.intentions:
            if intention['goal'] == "deliver_package" and self.is_charging:
                continue
            if intention['goal'] == "deliver_package" and  self.beliefs["battery_low"] and self.station.is_free == False:
                continue
            print(f"\n  [{self.name}] Executing plan for: {intention['goal']}")
            for step, action in enumerate(intention["actions"], 1):
                print(f"    Step {step}: {action}")
                if action != "wait_for_charge":
                    self.battery_level = self.battery_level - 5
                if self.battery_level <= 0:
                    print(f"agent dead")
                    break
                if self.beliefs["battery_low"] and action == "wait_for_charge" and (self.station.is_free or self.station.owner == self):
                    self.station.acquire(self)
                    self.is_charging = True
                    if self.battery_level !=100:
                        self.battery_level += 5
                    else:    
                        self.beliefs["battery_low"] = False
                        self.is_charging = False
                        self.station.release(self)
                print(f"battery level: {self.battery_level}%")
                print(f"Station status: {self.station.is_free}")
            print(f"  [{self.name}] Goal '{intention['goal']}' achieved!")

    def run_cycle(self, percepts: dict):
        """Run one BDI reasoning cycle."""
        print(f"\n{'='*50}")
        self.update_beliefs(percepts)
        self.deliberate()
        self.execute()



if __name__ == "__main__":
    print("=== BDI Agent Demo ===")

    station = ChargeStation()

    agent1 = BDIAgent("DeliveryBot1", station)
    agent2 = BDIAgent("DeliveryBot2", station)

    agent_list = [agent1, agent2]

    for agent in agent_list:

        # Register plans
        agent.register_plan(
            goal="deliver_package",
            preconditions={"has_package": True, "route_clear": True},
            actions=["navigate_to_destination", "verify_recipient", "hand_over_package", "confirm_delivery"],
        )

        agent.register_plan(
            goal="deliver_package",
            preconditions={"has_package": True, "route_clear": False},
            actions=["find_alternate_route", "navigate_alternate", "verify_recipient", "hand_over_package"],
        )

        agent.register_plan(
            goal="recharge",
            preconditions={"battery_low": True, "station_status": True, "is_owner": False},
            actions=["navigate_to_charger", "dock", "wait_for_charge"],
        )

        agent.register_plan(
            goal="charging",
            preconditions={"battery_low": True, "station_status": False, "is_owner": True},
            actions=["wait_for_charge"],
        )

        agent.register_plan(
            goal="recharge_wait",
            preconditions={"battery_low": True, "station_status": False, "is_owner": False},
            actions=["navigate_to_charger", "wait_for_station"],
            )
        
        # Add desires
        agent.add_desire("deliver_package", priority=2)
        agent.add_desire("charging", priority=3)
        agent.add_desire("recharge", priority=4)
        agent.add_desire("recharge_wait", priority=4)


    for i in range (0,10):
        
        # Cycle 1: Has package, route clear, battery ok
        agent1.run_cycle({"has_package": True, "route_clear": True, "station_status": station.is_free, "is_owner": station.owner == agent1})

        # Cycle 1: Has package, route clear, battery ok
        agent2.run_cycle({"has_package": True, "route_clear": True, "station_status": station.is_free, "is_owner": station.owner == agent2})