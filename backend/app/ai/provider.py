from abc import ABC, abstractmethod


class AIProvider(ABC):
    @abstractmethod
    async def analyze(self, screen_state: dict) -> dict:
        raise NotImplementedError
