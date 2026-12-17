"""003 · The bakery window

Shoppers and a shop-floor display want updates when a batch comes out of
the oven. Each recipient can join or leave independently. Joining more
than once must not cause duplicate updates for the same batch.

Adding a new kind of recipient must require no change to the baking routine.
"""

import datetime as dt
from dataclasses import dataclass
from random import random
from time import sleep
from typing import Protocol


# Entities
@dataclass
class Batch:
    pastries: list[str]


@dataclass
class Event:
    ready_batch: Batch
    timestamp: dt.datetime


# Interfaces
class Subscriber(Protocol):
    def subscribe(self, publisher: Publisher): ...
    def unsubscribe(self, publisher: Publisher): ...
    def notify(self, event: Event): ...


class Publisher(Protocol):
    def publish(self, event: Event): ...
    def accept_subscription(self, subscriber: Subscriber): ...
    def remove_subscription(self, subscriber: Subscriber): ...


# Implementations
class Shop:
    def __init__(self) -> None:
        self.subscriptions: list[Subscriber] = []

    def publish(self, event: Event):
        for subscription in self.subscriptions:
            subscription.notify(event)

    def accept_subscription(self, subscriber: Subscriber):
        if subscriber not in self.subscriptions:
            self.subscriptions.append(subscriber)

    def remove_subscription(self, subscriber: Subscriber):
        if subscriber in self.subscriptions:
            self.subscriptions.remove(subscriber)

    def bake_bunch(self):

        # Make Batch
        sleep(random())
        batch = Batch(["pastry 1", "pastry 2", "pastry 3"])

        # Publish Event
        event = Event(batch, dt.datetime.now())
        self.publish(event)


class Shopper:
    def __init__(self) -> None:
        self.name = "Shopper"

    def subscribe(self, publisher: Publisher):
        publisher.accept_subscription(self)

    def unsubscribe(self, publisher: Publisher):
        publisher.remove_subscription(self)

    def notify(self, event: Event):
        print(f"""
              Notification for {self.name} @ {event.timestamp}:
              {"".join([f"{pastry}, " for pastry in event.ready_batch.pastries])}
              """)


class ShopFloor:
    def __init__(self) -> None:
        self.name = "Shop Floor"

    def subscribe(self, publisher: Publisher):
        publisher.accept_subscription(self)

    def unsubscribe(self, publisher: Publisher):
        publisher.remove_subscription(self)

    def notify(self, event: Event):
        """To be used by the publisher"""
        print(f"""
              Notification for {self.name} @ {event.timestamp}:
              {"".join([f"{pastry}, " for pastry in event.ready_batch.pastries])}
              """)


class TestBakeryWindow:
    @staticmethod
    def test_shopper_joins_once_even_when_subscribing_twice():
        shop = Shop()
        ann = Shopper()
        ann.subscribe(shop)
        ann.subscribe(shop)
        assert shop.subscriptions.count(ann) == 1

    @staticmethod
    def test_one_batch_updates_the_display_once(monkeypatch, capsys):
        monkeypatch.setitem(globals(), "sleep", lambda _: None)
        shop = Shop()
        display = ShopFloor()
        display.subscribe(shop)
        shop.bake_bunch()
        assert capsys.readouterr().out.count("Notification for Shop Floor") == 1

    @staticmethod
    def test_ann_joins_twice_bo_leaves_and_display_stays(monkeypatch, capsys):
        monkeypatch.setitem(globals(), "sleep", lambda _: None)
        shop = Shop()
        ann, bo = Shopper(), Shopper()
        ann.name, bo.name = "Ann", "Bo"
        display = ShopFloor()
        for recipient in (ann, ann, bo, display):
            recipient.subscribe(shop)
        assert bo in shop.subscriptions, "Bo must join before leaving"
        bo.unsubscribe(shop)

        shop.bake_bunch()
        output = capsys.readouterr().out
        assert output.count("Notification for Ann") == 1
        assert "Notification for Bo" not in output
        assert output.count("Notification for Shop Floor") == 1

    @staticmethod
    def test_display_can_leave_twice_and_rejoin(capsys):
        shop = Shop()
        display = ShopFloor()
        event = Event(Batch(["Croissant"]), dt.datetime(2026, 1, 1))
        display.subscribe(shop)
        display.unsubscribe(shop)
        display.unsubscribe(shop)
        shop.publish(event)
        assert capsys.readouterr().out == ""

        display.subscribe(shop)
        shop.publish(event)
        assert capsys.readouterr().out.count("Notification for Shop Floor") == 1

    @staticmethod
    def test_new_recipient_gets_one_event_per_batch(monkeypatch):
        monkeypatch.setitem(globals(), "sleep", lambda _: None)
        events = []

        class BatchLog:
            def subscribe(self, publisher):
                publisher.accept_subscription(self)

            def unsubscribe(self, publisher):
                publisher.remove_subscription(self)

            def notify(self, event):
                events.append(event)

        shop = Shop()
        shop.bake_bunch()
        log = BatchLog()
        log.subscribe(shop)
        log.subscribe(shop)
        shop.bake_bunch()
        shop.bake_bunch()
        assert len(events) == 2
        assert events[0].ready_batch is not events[1].ready_batch

    @staticmethod
    def test_publish_alone_deduplicates_and_keeps_shops_independent(capsys):
        shop = Shop()
        display = ShopFloor()
        display.subscribe(shop)
        display.subscribe(shop)
        event = Event(Batch(["Croissant"]), dt.datetime(2026, 1, 1))
        Shop().publish(event)
        assert capsys.readouterr().out == ""
        shop.publish(event)
        assert capsys.readouterr().out.count("Croissant") == 1
