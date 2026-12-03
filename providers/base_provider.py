from abc import ABC, abstractmethod

class BaseProvider(ABC):
    """Common contract: invoke returns a JSON string; metrics are optional."""
    @abstractmethod
    def invoke(self, messages) -> str:
        raise NotImplementedError
