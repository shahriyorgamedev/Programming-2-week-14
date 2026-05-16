from abc import ABC, abstractmethod
from enum import Enum


class Journal:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.lines = []
        return cls._instance

    def write(self, text):
        self.lines.append(text)
        print(f"* {text}")

    def __len__(self):
        return len(self.lines)


class RoleKind(Enum):
    REORDERER = 1
    DISCOUNTER = 2
    TRACKER = 3


class Plan(ABC):
    @abstractmethod
    def suggest(self, stock):
        pass


class Restock(Plan):
    def __init__(self, limit):
        self.limit = limit

    def suggest(self, stock):
        return "REORDER" if stock < self.limit else None


class Promote(Plan):
    def __init__(self, limit):
        self.limit = limit

    def suggest(self, stock):
        return "DISCOUNT" if stock > self.limit else None


class Silent(Plan):
    def suggest(self, stock):
        return None


class Worker(ABC):
    @abstractmethod
    def process(self, stock):
        pass


class Officer(Worker):
    def __init__(self, name, plan):
        self.name = name
        self.plan = plan

    def process(self, stock):
        action = self.plan.suggest(stock)
        if action is not None:
            Journal().write(f"{self.name} {action} (stock={stock})")


class Warehouse:
    def __init__(self):
        self._officers = []

    def enroll(self, officer):
        self._officers.append(officer)

    def report(self, stock):
        Journal().write(f"stock={stock}")
        for officer in self._officers:
            officer.process(stock)


def make_reorderer(name):
    return Officer(name, Restock(10))


def make_discounter(name):
    return Officer(name, Promote(100))


def make_tracker(name):
    return Officer(name, Silent())


class OfficerFactory:
    _builders = {
        RoleKind.REORDERER: make_reorderer,
        RoleKind.DISCOUNTER: make_discounter,
        RoleKind.TRACKER: make_tracker,
    }

    @staticmethod
    def create(kind, name):
        builder = OfficerFactory._builders.get(kind)
        if builder is None:
            raise ValueError(f"Unknown role: {kind}")
        return builder(name)



wh = Warehouse()
wh.enroll(OfficerFactory.create(RoleKind.REORDERER, "Frodo"))
wh.enroll(OfficerFactory.create(RoleKind.DISCOUNTER, "Aragorn"))
wh.enroll(OfficerFactory.create(RoleKind.TRACKER, "Legolas"))

for stock in [50, 5, 150, 80]:
    wh.report(stock)

print(f"Total lines: {len(Journal().lines)}")