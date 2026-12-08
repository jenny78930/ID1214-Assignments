"""
Example 2: BDI Agent (Belief-Desire-Intention)
================================================
The gold standard for deliberative agents.
- Beliefs: What the agent knows about the world
- Desires: What the agent wants to achieve
- Intentions: What the agent has committed to doing

Run: python examples/02_bdi_agent.py
"""
class Package:
    def __init__(self, name):
        self.name = name
        self.status = "waiting"  # waiting -> in_transit -> delivered

PACKAGE_EFFECTS = {                 # action -> new package status
    "navigate_to_destination": "in_transit",
    "navigate_alternate": "in_transit",
    "hand_over_package": "delivered",
}

ACTION_COST = 5
FREE_ACTIONS = {"wait_for_charge", "wait_for_station"}
CHARGE_RATE = 25
RESERVE = 10
LOW_BATTERY = RESERVE + ACTION_COST * 4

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

    def __init__(self, name: str, station: ChargeStation, packages: list):
        self.name = name
        self.beliefs = {}          # Current knowledge about the world
        self.desires = []          # Goals the agent wants to achieve
        self.intentions = []       # Plans the agent is committed to
        self.plan_library = {}     # Available plans indexed by goal
        self.battery_level = 60    # Battery level 
        self.is_charging = False
        self.station = station
        self.packages = packages

    def update_beliefs(self, percepts: dict):
        """Update beliefs from new percepts."""
        self.beliefs.update(percepts)
        self.beliefs["has_package"] = self.current_package is not None
        if self.battery_level <= LOW_BATTERY:
            self.beliefs["battery_low"] = True

        elif not self.is_charging:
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
                        return

    def _check_preconditions(self, preconditions: dict) -> bool:
        """Check if preconditions are met by current beliefs."""
        for key, value in preconditions.items():
            if self.beliefs.get(key) != value:
                return False
        return True

    def plan_cost(self, actions):
        return sum(0 if a in FREE_ACTIONS else ACTION_COST for a in actions)

    def goal_achieved(self, goal, package=None):
        """Check the real state of the world, not just that the plan ran."""
        if goal == "deliver_package":
            return package is not None and package.status == "delivered"
        if goal in ("recharge", "charging"):
            return self.battery_level >= 100
        if goal == "recharge_wait":
            return self.station.owner is self
        return False

    @property
    def current_package(self):
        for p in self.packages:
            if p.status != "delivered":
                return p
        return None

    @property
    def alive(self):
        return self.battery_level > 0

    def execute(self):
        for intention in self.intentions:
            goal, actions = intention["goal"], intention["actions"]
            package = self.current_package
            print(f"\n  [{self.name}] Executing plan for: {goal}")
            for step, action in enumerate(actions, 1):
                print(f"    Step {step}: {action}")
                self._perform(action, goal, package)
                if not self.alive:
                    print(f"    [{self.name}] died")
                    break
                print(f"    Battery level: {self.battery_level}%")
                print(f"    Station free: {self.station.is_free}    (Owner: {self.station.owner.name if self.station.owner else 'None'})")
            
            if self.goal_achieved(goal, package):
                print(f"  [{self.name}] Goal '{goal}' ACHIEVED (verified)")
            else:
                print(f"  [{self.name}] Goal '{goal}' NOT yet achieved (battery {self.battery_level}%)")

    def _perform(self, action, goal, package):
        if action not in FREE_ACTIONS:
            self.battery_level = max(0, self.battery_level - ACTION_COST)
        if goal == "deliver_package" and package is not None and action in PACKAGE_EFFECTS:
            package.status = PACKAGE_EFFECTS[action]
            print(f"    [{self.name}] Package '{package.name}' status: {package.status}")
        if action == "wait_for_charge":
            self._charge()

    def _charge(self):
        if self.station.is_free or self.station.owner is self:
            self.station.acquire(self)
            self.is_charging = True
            self.battery_level = min(100, self.battery_level + CHARGE_RATE)
            if self.battery_level == 100:
                self.is_charging = False
                self.station.release(self)

    def run_cycle(self, percepts: dict):
        """Run one BDI reasoning cycle."""
        if not self.alive:
            print(f"  [{self.name}] is out of battery and does nothing")
            return
        print(f"\n{'='*50}")
        self.update_beliefs(percepts)
        self.deliberate()
        if not self.intentions:
            print(f"  [{self.name}] No intentions: idle")
        self.execute()



if __name__ == "__main__":
    print("=== BDI Agent Demo ===")

    station = ChargeStation()
    packages = [Package("Package1"), Package("Package2"), Package("Package3"), Package("Package4"), Package("Package5")]

    agent1 = BDIAgent("DeliveryBot1", station, packages)
    agent2 = BDIAgent("DeliveryBot2", station, packages)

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
            actions=["wait_for_station"],
            )
        
        # Add desires
        agent.add_desire("deliver_package", priority=2)
        agent.add_desire("charging", priority=3)
        agent.add_desire("recharge", priority=3)
        agent.add_desire("recharge_wait", priority=3)


    for i in range (0,10):
        route_clear = (i % 4 != 1)  # Simulate route being clear every 4th cycle, starting with cycle 1 (i=0)
        
        # Cycle 1: Has package, battery ok
        agent1.run_cycle({"route_clear": route_clear, "station_status": station.is_free, "is_owner": station.owner == agent1})

        # Cycle 1: Has package, battery ok
        agent2.run_cycle({"route_clear": route_clear, "station_status": station.is_free, "is_owner": station.owner == agent2})

        if all(p.status == "delivered" for p in packages):
            print("\nAll packages delivered")
            break

    print("\n=== Summary ===")
    for agent in agent_list:
        print(f"{agent.name}: battery {agent.battery_level}%, alive={agent.alive}")
    print("Packages:", [(p.name, p.status) for p in packages])