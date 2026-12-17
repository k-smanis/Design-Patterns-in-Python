"""002 · A florist's standing orders.

A florist keeps a wedding arrangement with flowers, quantities, and
handwritten notes for each bouquet.

Write a Python program that starts two orders from the same arrangement
without re-entering its details. Either order can be personalised by
changing flower quantities and editing bouquet notes. Changes to one
order must leave the other order and the florist's original unchanged.
"""

from copy import deepcopy
from dataclasses import dataclass

import pytest


@dataclass
class FlowerBunch:
    name: str
    count: int


@dataclass
class Bouquet:
    flowers: list[FlowerBunch]
    handwritten_note: str


@dataclass
class Arrangement:
    bouquets: list[Bouquet]


class Order:
    def __init__(self, arrangement: Arrangement) -> None:
        self.order = deepcopy(arrangement)

    def edit(self, arrangement: Arrangement):
        self.order = deepcopy(arrangement)

    def post(self):
        for bouquet in self.order.bouquets:
            print(
                f"Bouquet Note: {bouquet.handwritten_note}\nBouqet Flowers: {bouquet.flowers}"
            )


class TestFloristOrders:
    @staticmethod
    @pytest.mark.parametrize("edited_index", [0, 1])
    def test_personalising_either_order_leaves_the_others_unchanged(edited_index: int):
        original = Arrangement(
            [
                Bouquet([FlowerBunch("White roses", 12)], "Best wishes!"),
                Bouquet([FlowerBunch("Lilies", 3)], "With love"),
            ]
        )
        orders = [Order(original), Order(original)]
        edited = orders[edited_index].order
        other = orders[1 - edited_index].order
        assert edited == other == original

        bouquet = edited.bouquets[0]
        bouquet.flowers[0].count *= 2
        bouquet.handwritten_note = "Congratulations!"
        edited.bouquets[1].flowers.clear()

        assert edited.bouquets[0].flowers[0].count == 24
        assert edited.bouquets[0].handwritten_note == "Congratulations!"
        for unchanged in (original, other):
            assert unchanged.bouquets[0].flowers[0].count == 12
            assert unchanged.bouquets[0].handwritten_note == "Best wishes!"
            assert unchanged.bouquets[1].flowers == [FlowerBunch("Lilies", 3)]

    @staticmethod
    def test_edit_copies_the_replacement_arrangement():
        order = Order(Arrangement([]))
        replacement = Arrangement([Bouquet([FlowerBunch("Roses", 6)], "Thank you")])
        order.edit(replacement)
        replacement.bouquets[0].flowers[0].count = 1
        replacement.bouquets.clear()

        assert order.order.bouquets[0].flowers[0].count == 6
        assert order.order.bouquets[0].handwritten_note == "Thank you"

    @staticmethod
    def test_adding_a_bouquet_to_an_initially_empty_order():
        original = Arrangement([])
        order = Order(original)
        order.order.bouquets.append(Bouquet([], "With love"))

        assert original.bouquets == []
        assert Order(original).order.bouquets == []


if __name__ == "__main__":
    bouquet_1_flowers = [
        FlowerBunch("White roses", 12),
        FlowerBunch("Pink peonies", 5),
        FlowerBunch("Lilies", 3),
    ]
    bouquet_1 = Bouquet(bouquet_1_flowers, "Best wishes!")

    bouquet_2_flowers = [
        FlowerBunch("Lilies", 3),
        FlowerBunch("Baby's breath", 6),
        FlowerBunch("Eucalyptus", 4),
    ]
    bouquet_2 = Bouquet(bouquet_2_flowers, "With love, your friends.")

    arrangement = Arrangement([bouquet_1, bouquet_2])

    order = Order(arrangement)
