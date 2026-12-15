from dataclasses import dataclass, replace
from uuid import uuid4


class ProfileNotFound(Exception):
    pass


class RequirementNotFound(Exception):
    pass


class InvalidTransition(Exception):
    pass


class InvalidInput(Exception):
    pass


def _text(value: str, maximum: int) -> str:
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= maximum:
        raise InvalidInput("Die Eingabe ist leer oder überschreitet die zulässige Länge.")
    return value.strip()


@dataclass(frozen=True)
class Requirement:
    id: str
    description: str
    confirmed: bool = False


@dataclass(frozen=True)
class JobProfile:
    id: str
    title: str
    requirements: tuple[Requirement, ...]
    status: str = "draft"
    version: int = 1

    @classmethod
    def create(cls, title: str, descriptions: list[str]) -> "JobProfile":
        if not 1 <= len(descriptions) <= 30:
            raise InvalidInput("Ein Stellenprofil benötigt 1 bis 30 Anforderungen.")
        return cls(
            id=str(uuid4()), title=_text(title, 120),
            requirements=tuple(Requirement(str(uuid4()), _text(text, 500)) for text in descriptions),
        )

    def _require_draft(self) -> None:
        if self.status != "draft":
            raise InvalidTransition("Eine bestätigte Profilfassung ist unveränderlich.")

    def rename(self, title: str) -> "JobProfile":
        self._require_draft()
        return replace(self, title=_text(title, 120))

    def edit_requirement(self, requirement_id: str, description: str) -> "JobProfile":
        self._require_draft()
        return self._change_requirement(requirement_id, description=_text(description, 500), confirmed=False)

    def confirm_requirement(self, requirement_id: str) -> "JobProfile":
        self._require_draft()
        return self._change_requirement(requirement_id, confirmed=True)

    def _change_requirement(self, requirement_id: str, **changes) -> "JobProfile":
        if not any(item.id == requirement_id for item in self.requirements):
            raise RequirementNotFound()
        return replace(self, requirements=tuple(
            replace(item, **changes) if item.id == requirement_id else item
            for item in self.requirements
        ))

    def confirm(self) -> "JobProfile":
        if self.status == "confirmed":
            return self
        if not self.requirements or not all(item.confirmed for item in self.requirements):
            raise InvalidTransition("Bestätige zunächst jede einzelne Anforderung.")
        return replace(self, status="confirmed")
