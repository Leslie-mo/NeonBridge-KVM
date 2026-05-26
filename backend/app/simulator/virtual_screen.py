from .scenarios import DEFAULT_SCENARIO, SCENARIOS


class VirtualScreen:
    def __init__(self) -> None:
        self.scenario = DEFAULT_SCENARIO

    def state(self) -> dict:
        scenario = SCENARIOS[self.scenario]
        return {
            "mode": "simulation",
            "scenario": self.scenario,
            "available_scenarios": list(SCENARIOS.keys()),
            **scenario,
        }

    def set_scenario(self, scenario: str) -> dict:
        if scenario not in SCENARIOS:
            raise ValueError("Unknown scenario")
        self.scenario = scenario
        return self.state()

    def reset(self) -> dict:
        self.scenario = DEFAULT_SCENARIO
        return self.state()
