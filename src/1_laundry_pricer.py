"""001 · The laundry counter.

A laundry weighs each bag once. Write a Python program that can quote any
of its three services for the same bag without changing the weighing or
receipt code.

Pricing rules:
- Standard costs €3 per kg, with a €12 minimum charge.
- Express costs €5 per kg plus a €4 flat fee.
- Prepaid costs €4 per kg for the portion of the weight above 5 kg.

Accept positive weights. The original brief calls for whole kilograms.
For this attempt, positive fractional kilograms are allowed as well.
Reject zero and negative weights.
"""

import uuid
from enum import Enum
from typing import ClassVar

import pytest


class Bag:
    def __init__(self, weight: float) -> None:
        self.weight = weight
        self.receipt_code = str(uuid.uuid1())


class PricingModel(Enum):
    STANDARD = 1
    EXPRESS = 2
    PREPAID = 3


class Pricer:
    def get_price(self, weight: float) -> float:
        raise NotImplementedError


class StandardPricer(Pricer):
    def __init__(self) -> None:
        self.per_kg: float = 3
        self.min_fee: float = 12

    def get_price(self, weight: float):
        if weight <= 0:
            raise ValueError("Weight cannot be 0")
        return max(self.min_fee, weight * self.per_kg)


class ExpressPricer(Pricer):
    def __init__(self) -> None:
        self.per_kg: float = 5
        self.fixed_fee: float = 4

    def get_price(self, weight: float) -> float:
        if weight <= 0:
            raise ValueError("Weight cannot be 0")
        return self.fixed_fee + weight * self.per_kg


class PrepaidPricer(Pricer):
    def __init__(self) -> None:
        self.per_kg: float = 4
        self.weight_bound: float = 5

    def get_price(self, weight: float):
        if weight <= 0:
            raise ValueError("Weight cannot be 0")
        return (weight - 5) * self.per_kg if weight > 5 else 0


class Laundry:
    pricing_models: ClassVar[dict[PricingModel, type[Pricer]]] = {
        PricingModel.STANDARD: StandardPricer,
        PricingModel.EXPRESS: ExpressPricer,
        PricingModel.PREPAID: PrepaidPricer,
    }

    @classmethod
    def get_price(cls, bag: Bag, pricing_model: PricingModel) -> float:
        pricer: Pricer = cls.pricing_models[pricing_model]()
        return pricer.get_price(bag.weight)


class TestLaundryPricing:
    @staticmethod
    def test_same_three_kg_bag_can_use_each_service() -> None:
        bag = Bag(3)

        assert Laundry.get_price(bag, PricingModel.EXPRESS) == 19
        assert Laundry.get_price(bag, PricingModel.PREPAID) == 0
        assert Laundry.get_price(bag, PricingModel.STANDARD) == 12
        assert Laundry.get_price(bag, PricingModel.EXPRESS) == 19

    @staticmethod
    @pytest.mark.parametrize("weight, expected", [(4, 12), (5, 15)])
    def test_standard_price_at_and_above_minimum(weight: int, expected: int) -> None:
        assert Laundry.get_price(Bag(weight), PricingModel.STANDARD) == expected

    @staticmethod
    @pytest.mark.parametrize("weight, expected", [(5, 0), (6, 4), (7, 8)])
    def test_prepaid_price_at_and_above_allowance(weight: int, expected: int) -> None:
        assert Laundry.get_price(Bag(weight), PricingModel.PREPAID) == expected

    @staticmethod
    @pytest.mark.parametrize("model", list(PricingModel))
    def test_zero_weight_is_rejected(model: PricingModel) -> None:
        with pytest.raises(ValueError):
            Laundry.get_price(Bag(0), model)


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
