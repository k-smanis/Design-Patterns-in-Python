"""004 · Two taxi receipts

An expenses team receives taxi receipts from two cab companies. One reports
distance in metres and fares in cents. The other reports distance in
kilometres and fares in decimal euros. Both receipt formats are fixed.

Produce one reimbursement summary showing the total distance in kilometres
and the total fare in euros across all trips. Adding a third receipt format
must leave the summary calculation unchanged.
"""

from decimal import Decimal
from enum import Enum
from typing import Protocol


class DISTANCE_UNIT(Enum):
    KM = "km"
    M = "m"


class FARE_UNIT(Enum):
    EUROS = "euros"
    CENTS = "cents"


class Distance:
    def __init__(self, value: float, unit: DISTANCE_UNIT) -> None:
        self.value: float = value
        self.unit: DISTANCE_UNIT = unit


class Fare:
    def __init__(self, value: Decimal, unit: FARE_UNIT) -> None:
        self.value: Decimal = Decimal(str(value))
        self.unit: FARE_UNIT = unit


class Receipt(Protocol):
    distance: Distance
    fare: Fare


class OriginalReceipt:
    def __init__(
        self,
        distance_value: float,
        distance_unit: DISTANCE_UNIT,
        fare_value: Decimal,
        fare_unit: FARE_UNIT,
    ) -> None:
        self.distance: Distance = Distance(distance_value, distance_unit)
        self.fare: Fare = Fare(fare_value, fare_unit)


class ReimbersementReceipt:
    def __init__(
        self,
        distance_value: float,
        fare_value: Decimal,
    ) -> None:
        self.distance: Distance = Distance(distance_value, DISTANCE_UNIT.KM)
        self.fare: Fare = Fare(fare_value, FARE_UNIT.EUROS)


class ReceiptAdapter:
    def __init__(
        self, target_distance_unit: DISTANCE_UNIT, target_fare_unit: FARE_UNIT
    ) -> None:
        self.target_distance_unit: DISTANCE_UNIT = target_distance_unit
        self.target_fare_unit: FARE_UNIT = target_fare_unit

    def transform_receipt(self, receipt: Receipt) -> ReimbersementReceipt:

        # Default Values
        new_distance = Distance(
            value=receipt.distance.value, unit=receipt.distance.unit
        )
        new_fare = Fare(value=receipt.fare.value, unit=receipt.fare.unit)

        # Non-Default Values
        if receipt.distance.unit == DISTANCE_UNIT.M:
            new_distance.value = receipt.distance.value / 1000

        if receipt.fare.unit == FARE_UNIT.CENTS:
            new_fare.value = round(receipt.fare.value / 100, 2)

        new_receipt: ReimbersementReceipt = ReimbersementReceipt(
            distance_value=new_distance.value, fare_value=new_fare.value
        )

        return new_receipt


class ExpensesTeam:
    def __init__(self) -> None:
        self.receipt_adapter = ReceiptAdapter(
            target_distance_unit=DISTANCE_UNIT.KM, target_fare_unit=FARE_UNIT.EUROS
        )
        self.total_reimbersement: ReimbersementReceipt = ReimbersementReceipt(
            distance_value=0, fare_value=Decimal(0)
        )

    def receive_receipt(self, receipt: Receipt):

        new_reimbersement_receipt: ReimbersementReceipt = (
            self.receipt_adapter.transform_receipt(receipt=receipt)
        )

        self.total_reimbersement.distance.value += (
            new_reimbersement_receipt.distance.value
        )
        self.total_reimbersement.fare.value += new_reimbersement_receipt.fare.value

    def print_total_expenditure(self):
        print(
            f"Total Distance: {self.total_reimbersement.distance.value}km\nTotal Fares: {self.total_reimbersement.fare.value}"
        )


class CabCompany:
    def __init__(self, expenses_team: ExpensesTeam) -> None:
        self.receipts: list[Receipt] = []
        self.expenses_team = expenses_team

    def send_receipt(self, receipt: Receipt):
        self.expenses_team.receive_receipt(receipt)


class TestTaxiReceipts:
    @staticmethod
    def test_combined_summary():
        team = ExpensesTeam()
        a = OriginalReceipt(1500, DISTANCE_UNIT.M, Decimal("650"), FARE_UNIT.CENTS)
        b = OriginalReceipt(2.5, DISTANCE_UNIT.KM, Decimal("8.20"), FARE_UNIT.EUROS)
        company_a, company_b = CabCompany(team), CabCompany(team)
        company_a.send_receipt(a)
        company_b.send_receipt(b)
        total = team.total_reimbersement
        assert total.distance.value == 4
        assert isinstance(total.fare.value, Decimal)
        assert total.fare.value == Decimal("14.70")
        assert (total.distance.unit, total.fare.unit) == (
            DISTANCE_UNIT.KM,
            FARE_UNIT.EUROS,
        )

    @staticmethod
    def test_one_kilometre_in_metres():
        team = ExpensesTeam()
        team.receive_receipt(
            OriginalReceipt(1000, DISTANCE_UNIT.M, Decimal("0"), FARE_UNIT.CENTS)
        )
        assert team.total_reimbersement.distance.value == 1

    @staticmethod
    def test_one_euro_in_cents():
        team = ExpensesTeam()
        team.receive_receipt(
            OriginalReceipt(0, DISTANCE_UNIT.M, Decimal("100"), FARE_UNIT.CENTS)
        )
        assert team.total_reimbersement.fare.value == Decimal("1.00")

    @staticmethod
    def test_kilometres_and_euros_pass_through_and_teams_are_independent():
        first, second = ExpensesTeam(), ExpensesTeam()
        receipt = OriginalReceipt(
            2.5, DISTANCE_UNIT.KM, Decimal("8.20"), FARE_UNIT.EUROS
        )
        CabCompany(first).send_receipt(receipt)
        assert first.total_reimbersement.distance.value == 2.5
        assert first.total_reimbersement.fare.value == Decimal("8.20")
        assert second.total_reimbersement.distance.value == 0
        assert second.total_reimbersement.fare.value == Decimal("0.00")

    @staticmethod
    def test_repeated_conversion_preserves_original():
        receipt = OriginalReceipt(1500, DISTANCE_UNIT.M, Decimal("650"), FARE_UNIT.CENTS)
        adapter = ReceiptAdapter(DISTANCE_UNIT.KM, FARE_UNIT.EUROS)
        first = adapter.transform_receipt(receipt)
        second = adapter.transform_receipt(receipt)
        assert first.distance.value == second.distance.value
        assert first.fare.value == second.fare.value
        assert (receipt.distance.value, receipt.distance.unit) == (
            1500,
            DISTANCE_UNIT.M,
        )
        assert (receipt.fare.value, receipt.fare.unit) == (
            Decimal("650"),
            FARE_UNIT.CENTS,
        )

    @staticmethod
    def test_third_supplier_using_metres_and_euros():
        class ThirdReceipt:
            def __init__(self):
                self.distance = Distance(500, DISTANCE_UNIT.M)
                self.fare = Fare(Decimal("3.00"), FARE_UNIT.EUROS)

        team = ExpensesTeam()
        CabCompany(team).send_receipt(ThirdReceipt())
        total = team.total_reimbersement
        assert (total.distance.value, total.fare.value) == (0.5, Decimal("3.00"))

    @staticmethod
    def test_decimal_fares_add_to_exact_cents():
        team = ExpensesTeam()
        company = CabCompany(team)
        for fare in (Decimal("0.10"), Decimal("0.20")):
            company.send_receipt(
                OriginalReceipt(1, DISTANCE_UNIT.KM, fare, FARE_UNIT.EUROS)
            )
        assert team.total_reimbersement.fare.value == Decimal("0.30")


if __name__ == "__main__":
    pass
