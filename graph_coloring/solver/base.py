from abc import ABC, abstractmethod


class BaseSolver(ABC):
    """Minimal common interface shared by all graph-coloring solvers."""

    def __init__(self, *args, **kwargs):
        self.args = args
        self.kwargs = kwargs

    def run(self, *args, **kwargs) -> None:
        """Run the solver implementation."""
        self._solve(*args, **kwargs)

    @abstractmethod
    def _solve(self, *args, **kwargs) -> None:
        """Implement the solver algorithm."""
        raise NotImplementedError

    def name(self) -> str:
        return self.__class__.__name__
