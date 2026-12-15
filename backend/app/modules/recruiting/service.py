from collections.abc import Callable
from typing import Protocol

from .domain import JobProfile


class ProfileRepository(Protocol):
    def add(self, profile: JobProfile) -> JobProfile: ...
    def get(self, profile_id: str) -> JobProfile: ...
    def list(self) -> list[JobProfile]: ...
    def change(self, profile_id: str, transition: Callable[[JobProfile], JobProfile]) -> JobProfile: ...


class JobProfiles:
    def __init__(self, repository: ProfileRepository):
        self.repository = repository

    def create(self, title: str, requirements: list[str]) -> JobProfile:
        return self.repository.add(JobProfile.create(title, requirements))

    def get(self, profile_id: str) -> JobProfile:
        return self.repository.get(profile_id)

    def list(self) -> list[JobProfile]:
        return self.repository.list()

    def rename(self, profile_id: str, title: str) -> JobProfile:
        return self.repository.change(profile_id, lambda profile: profile.rename(title))

    def edit_requirement(self, profile_id: str, requirement_id: str, description: str) -> JobProfile:
        return self.repository.change(profile_id, lambda profile: profile.edit_requirement(requirement_id, description))

    def confirm_requirement(self, profile_id: str, requirement_id: str) -> JobProfile:
        return self.repository.change(profile_id, lambda profile: profile.confirm_requirement(requirement_id))

    def confirm(self, profile_id: str) -> JobProfile:
        return self.repository.change(profile_id, JobProfile.confirm)
