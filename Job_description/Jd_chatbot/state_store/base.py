from abc import ABC, abstractmethod
from Job_description.Jd_chatbot.models import ChatState

class StateStore(ABC):
    @abstractmethod
    def get(self, user_id: str) -> ChatState | None:
        pass

    @abstractmethod
    def save(self, state: ChatState) -> None:
        pass

    @abstractmethod
    def delete(self, user_id: str) -> None:
        pass