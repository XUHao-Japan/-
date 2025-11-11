from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass
class LLMProvider(ABC):
    @abstractmethod
    def generate(self, system: Optional[str], user: str) -> str:
        raise NotImplementedError

