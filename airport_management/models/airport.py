"""Airport model."""

from __future__ import annotations

from dataclasses import dataclass, field

from airport_management.exceptions import DuplicateError, StateError, ValidationError


@dataclass
class Runway:
    name: str
    length_m: float
    is_active: bool = True

    def __post_init__(self) -> None:
        if self.length_m <= 0:
            raise ValidationError("Runway length must be positive", field="length_m")
        if not self.name:
            raise ValidationError("Runway name cannot be empty", field="name")


@dataclass
class Gate:
    number: str
    terminal: str
    is_occupied: bool = False

    def occupy(self) -> None:
        if self.is_occupied:
            raise StateError(f"Gate {self.number} is already occupied")
        self.is_occupied = True

    def release(self) -> None:
        if not self.is_occupied:
            raise StateError(f"Gate {self.number} is not occupied")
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
            raise ValidationError(
                "Airport code must be exactly 3 characters", field="code"
            )
        if not (-90 <= self.latitude <= 90):
            raise ValidationError(
                "Latitude must be between -90 and 90", field="latitude"
            )
        if not (-180 <= self.longitude <= 180):
            raise ValidationError(
                "Longitude must be between -180 and 180", field="longitude"
            )

    @property
    def active_runways(self) -> list[Runway]:
        return [r for r in self.runways if r.is_active]

    @property
    def available_gates(self) -> list[Gate]:
        return [g for g in self.gates if not g.is_occupied]

    def add_runway(self, runway: Runway) -> None:
        if any(r.name == runway.name for r in self.runways):
            raise DuplicateError("Runway", runway.name)
        self.runways.append(runway)

    def add_gate(self, gate: Gate) -> None:
        if any(g.number == gate.number and g.terminal == gate.terminal for g in self.gates):
            raise DuplicateError("Gate", f"{gate.number} in terminal {gate.terminal}")
        self.gates.append(gate)

    def find_available_gate(self, terminal: str | None = None) -> Gate | None:
        for gate in self.gates:
            if gate.is_occupied:
                continue
            if terminal is None or gate.terminal == terminal:
                return gate
        return None
