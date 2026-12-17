"""005 · Community garden plots

A community garden reviews a list of applicants whose local residency
has already been verified. A resident qualifies for a plot if they have
no garden or have a mobility exemption. Suspended members never qualify.

Evaluate each resident and record their eligibility. When circumstances
change, run the same checks again to update each resident's status.
"""

from enum import Enum
from typing import Protocol

import pytest


class HAS_GARDEN(Enum):
    TRUE = True
    FALSE = False


class HAS_MOBILITY_EXEMPTION(Enum):
    TRUE = True
    FALSE = False


class IS_SUSPENDED(Enum):
    TRUE = True
    FALSE = False


class IS_ELIGIBLE(Enum):
    TRUE = True
    FALSE = False


class Specification(Protocol):
    def is_satisfied(self, resident: Resident): ...


class GardenSpecification:
    def __init__(self, has_garden: HAS_GARDEN) -> None:
        self.has_garden = has_garden

    def is_satisfied(self, resident: Resident):
        return self.has_garden == resident.has_garden


class MobilitySpecification:
    def __init__(self, has_mobility_exemption: HAS_MOBILITY_EXEMPTION) -> None:
        self.has_mobility_exemption = has_mobility_exemption

    def is_satisfied(self, resident: Resident):
        return self.has_mobility_exemption == resident.has_mobility_exemption


class SuspencionSpecification:
    def __init__(self, is_suspended: IS_SUSPENDED) -> None:
        self.is_suspended = is_suspended

    def is_satisfied(self, resident: Resident):
        return self.is_suspended == resident.is_suspended


class Resident:
    def __init__(
        self,
        name: str,
        has_garden: HAS_GARDEN,
        has_mobility_exemption: HAS_MOBILITY_EXEMPTION,
        is_suspended: IS_SUSPENDED,
    ) -> None:
        self.name: str = name
        self.has_garden: HAS_GARDEN = has_garden
        self.has_mobility_exemption: HAS_MOBILITY_EXEMPTION = has_mobility_exemption
        self.is_suspended: IS_SUSPENDED = is_suspended
        self.is_eligible: IS_ELIGIBLE

    def set_eligibility(self, is_eligible: IS_ELIGIBLE):
        self.is_eligible = is_eligible


class CommunityGarden:
    def __init__(self) -> None:
        self.residents: list[Resident] = []

    def check_eligibilities(self):
        # Define Specifications
        garden_specification = GardenSpecification(HAS_GARDEN.FALSE)
        mobility_specification = MobilitySpecification(HAS_MOBILITY_EXEMPTION.TRUE)
        suspension_specification = SuspencionSpecification(IS_SUSPENDED.FALSE)

        # Check Candidates
        for resident in self.residents:
            eligibility: bool = (
                garden_specification.is_satisfied(resident)
                or mobility_specification.is_satisfied(resident)
            ) and suspension_specification.is_satisfied(resident)

            resident.set_eligibility(
                IS_ELIGIBLE.TRUE if eligibility else IS_ELIGIBLE.FALSE
            )


class TestCommunityGarden:
    @staticmethod
    @pytest.mark.parametrize(
        "has_garden, exempt, suspended, expected",
        [
            (HAS_GARDEN.FALSE, HAS_MOBILITY_EXEMPTION.FALSE, IS_SUSPENDED.FALSE, IS_ELIGIBLE.TRUE),
            (HAS_GARDEN.FALSE, HAS_MOBILITY_EXEMPTION.TRUE, IS_SUSPENDED.FALSE, IS_ELIGIBLE.TRUE),
            (HAS_GARDEN.TRUE, HAS_MOBILITY_EXEMPTION.FALSE, IS_SUSPENDED.FALSE, IS_ELIGIBLE.FALSE),
            (HAS_GARDEN.TRUE, HAS_MOBILITY_EXEMPTION.TRUE, IS_SUSPENDED.FALSE, IS_ELIGIBLE.TRUE),
            (HAS_GARDEN.FALSE, HAS_MOBILITY_EXEMPTION.FALSE, IS_SUSPENDED.TRUE, IS_ELIGIBLE.FALSE),
            (HAS_GARDEN.FALSE, HAS_MOBILITY_EXEMPTION.TRUE, IS_SUSPENDED.TRUE, IS_ELIGIBLE.FALSE),
            (HAS_GARDEN.TRUE, HAS_MOBILITY_EXEMPTION.FALSE, IS_SUSPENDED.TRUE, IS_ELIGIBLE.FALSE),
            (HAS_GARDEN.TRUE, HAS_MOBILITY_EXEMPTION.TRUE, IS_SUSPENDED.TRUE, IS_ELIGIBLE.FALSE),
        ],
    )
    def test_individual_resident(has_garden, exempt, suspended, expected):
        garden = CommunityGarden()
        applicant = Resident("Ari", has_garden, exempt, suspended)
        garden.residents.append(applicant)
        garden.check_eligibilities()
        assert applicant.is_eligible is expected

    @staticmethod
    def test_mixed_waiting_list():
        garden = CommunityGarden()
        applicants = [
            Resident("Ann", HAS_GARDEN.FALSE, HAS_MOBILITY_EXEMPTION.FALSE, IS_SUSPENDED.TRUE),
            Resident("Bo", HAS_GARDEN.TRUE, HAS_MOBILITY_EXEMPTION.TRUE, IS_SUSPENDED.FALSE),
            Resident("Cam", HAS_GARDEN.TRUE, HAS_MOBILITY_EXEMPTION.FALSE, IS_SUSPENDED.FALSE),
            Resident("Dee", HAS_GARDEN.FALSE, HAS_MOBILITY_EXEMPTION.FALSE, IS_SUSPENDED.FALSE),
        ]
        garden.residents.extend(applicants)
        garden.check_eligibilities()
        assert [person.is_eligible for person in applicants] == [
            IS_ELIGIBLE.FALSE,
            IS_ELIGIBLE.TRUE,
            IS_ELIGIBLE.FALSE,
            IS_ELIGIBLE.TRUE,
        ]

    @staticmethod
    def test_recheck_after_suspension_changes():
        garden = CommunityGarden()
        applicant = Resident(
            "Sam", HAS_GARDEN.FALSE, HAS_MOBILITY_EXEMPTION.FALSE, IS_SUSPENDED.FALSE
        )
        garden.residents.append(applicant)
        for suspended, expected in [
            (IS_SUSPENDED.FALSE, IS_ELIGIBLE.TRUE),
            (IS_SUSPENDED.TRUE, IS_ELIGIBLE.FALSE),
            (IS_SUSPENDED.FALSE, IS_ELIGIBLE.TRUE),
        ]:
            applicant.is_suspended = suspended
            garden.check_eligibilities()
            assert applicant.is_eligible is expected

    @staticmethod
    def test_empty_waiting_list():
        garden = CommunityGarden()
        garden.check_eligibilities()
        assert garden.residents == []

    @staticmethod
    @pytest.mark.skip(reason="The current interface only represents local residents.")
    def test_nonresident_with_mobility_exemption_is_ineligible():
        pass
