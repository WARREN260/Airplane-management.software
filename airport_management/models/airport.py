"""Airport model."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Runway:
    name: str
    length_m: float
    is_active: bool = True

    def __post_init__(self) -> None:
        if self.length_m <= 0:
            raise ValueError("Runway length must be positive")
        if not self.name:
            raise ValueError("Runway name cannot be empty")


@dataclass
class Gate:
    number: str
    terminal: str
    is_occupied: bool = False

    def occupy(self) -> None:
        if self.is_occupied:
            raise RuntimeError(f"Gate {self.number} is already occupied")
        self.is_occupied = True

    def release(self) -> None:
        if not self.is_occupied:
            raise RuntimeError(f"Gate {self.number} is not occupied")
        self.is_occupied = False


@dataclass
class Airport:
    code: str
    name: str
    city: str
    country: str
    latitude: float
    longitude: float
    runways: list[Runway] = field(default_factory=list)
    gates: list[Gate] = field(default_factory=list)

    def __post_init__(self) -> None:
        if len(self.code) != 3:
            raise ValueError("Airport code must be exactly 3 characters")
        if not (-90 <= self.latitude <= 90):
            raise ValueError("Latitude must be between -90 and 90")
        if not (-180 <= self.longitude <= 180):
            raise ValueError("Longitude must be between -180 and 180")

    @property
    def active_runways(self) -> list[Runway]:
        return [r for r in self.runways if r.is_active]

    @property
    def available_gates(self) -> list[Gate]:
        return [g for g in self.gates if not g.is_occupied]

    def add_runway(self, runway: Runway) -> None:
        if any(r.name == runway.name for r in self.runways):
            raise ValueError(f"Runway {runway.name} already exists")
        self.runways.append(runway)

    def add_gate(self, gate: Gate) -> None:
        if any(g.number == gate.number and g.terminal == gate.terminal for g in self.gates):
            raise ValueError(f"Gate {gate.number} in terminal {gate.terminal} already exists")
        self.gates.append(gate)

    def find_available_gate(self, terminal: str | None = None) -> Gate | None:
        for gate in self.gates:
            if gate.is_occupied:
                continue
            if terminal is None or gate.terminal == terminal:
                return gate
        return None
