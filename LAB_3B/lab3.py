# Lab 3: Rule-Based Automotive Expert System

# Each rule contains:
# - a name
# - a set of required facts
# - a diagnosis
# - an explanation

RULES = [
    {
        "name": "Flat battery",
        "conditions": {
            "engine_does_not_crank",
            "headlights_dim"
        },
        "diagnosis": "flat_battery",
        "explanation": "The battery may be discharged."
    },
    {
        "name": "Starter motor problem",
        "conditions": {
            "engine_does_not_crank",
            "headlights_normal"
        },
        "diagnosis": "starter_motor_problem",
        "explanation": "The starter motor or its circuit may be faulty."
    },
    {
        "name": "Low fuel",
        "conditions": {
            "engine_cranks",
            "engine_does_not_start",
            "fuel_gauge_low"
        },
        "diagnosis": "low_fuel",
        "explanation": "The fuel level may be too low."
    },
    {
        "name": "Stuck steering lock",
        "conditions": {
            "steering_wheel_does_not_turn",
            "ignition_key_does_not_turn"
        },
        "diagnosis": "stuck_steering_lock",
        "explanation": "The steering lock may be stuck, preventing the steering wheel from turning."
    }
]


def run_expert_system(facts):
    """Apply rules to the supplied facts and return diagnoses."""

    diagnoses = []

    for rule in RULES:
        if rule["conditions"].issubset(facts):
            diagnosis = rule["diagnosis"]

            if diagnosis not in diagnoses:
                diagnoses.append(diagnosis)

                print(f"Rule fired: {rule['name']}")
                print(f"Diagnosis: {diagnosis}")
                print(f"Explanation: {rule['explanation']}")
                print()

    if not diagnoses:
        print("No diagnosis could be made from the supplied facts.")

    return diagnoses


TEST_CASES = [
    (
        "Test A: Starter motor problem",
        {"engine_does_not_crank", "headlights_normal"},
    ),
    (
        "Test B: Low fuel",
        {"engine_cranks", "engine_does_not_start", "fuel_gauge_low"},
    ),
    (
        "Test C: New rule (stuck steering lock)",
        {"steering_wheel_does_not_turn", "ignition_key_does_not_turn"},
    ),
    (
        "Test D: Several rules match (contradictory facts)",
        {"engine_does_not_crank", "headlights_dim", "headlights_normal"},
    ),
]


def main():
    for name, facts in TEST_CASES:
        print("=" * 60)
        print(name)
        print("=" * 60)

        print("Supplied facts:")
        for fact in sorted(facts):
            print(f"- {fact}")

        print("\nRunning the expert system...\n")
        diagnoses = run_expert_system(facts)

        print("Final diagnoses:", diagnoses)
        print()


if __name__ == "__main__":
    main()