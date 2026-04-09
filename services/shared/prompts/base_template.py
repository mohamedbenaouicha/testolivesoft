from abc import ABC, abstractmethod


class BaseTemplate(ABC):
    @property
    @abstractmethod
    def domain(self) -> str:
        raise NotImplementedError

    @property
    @abstractmethod
    def language(self) -> str:
        raise NotImplementedError

    @property
    @abstractmethod
    def templates(self) -> dict[str, str]:
        raise NotImplementedError
