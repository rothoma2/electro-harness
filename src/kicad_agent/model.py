"""Normalized circuit model and validation rules."""

from dataclasses import dataclass, field
import re
from typing import Any

SUPPORTED_SYMBOLS = {
    "Device:R": ("1", "2"),
    "Device:LED": ("1", "2"),
    "Device:C": ("1", "2"),
    "Connector_Generic:Conn_01x02": ("1", "2"),
    "power:VCC": ("1",),
    "power:GND": ("1",),
}
PIN_ENDPOINT = re.compile(r"^[A-Za-z][A-Za-z0-9_]*\.[A-Za-z0-9]+$")


@dataclass(frozen=True)
class Component:
    reference: str
    symbol: str
    value: str
    pins: dict[str, str]


@dataclass(frozen=True)
class Net:
    name: str
    connections: tuple[str, ...]


@dataclass(frozen=True)
class CircuitSpec:
    name: str
    description: str
    components: tuple[Component, ...]
    nets: tuple[Net, ...]
    assumptions: tuple[str, ...] = field(default_factory=tuple)

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "CircuitSpec":
        components = tuple(Component(**item) for item in raw.get("components", []))
        nets = tuple(Net(name=item["name"], connections=tuple(item["connections"])) for item in raw.get("nets", []))
        spec = cls(
            name=raw["name"],
            description=raw.get("description", ""),
            components=components,
            nets=nets,
            assumptions=tuple(raw.get("assumptions", [])),
        )
        spec.validate()
        return spec

    def validate(self) -> None:
        if not re.fullmatch(r"[A-Za-z0-9_-]+", self.name):
            raise ValueError("name must contain only letters, numbers, underscores, and hyphens")
        references = [component.reference for component in self.components]
        if len(references) != len(set(references)):
            raise ValueError("component references must be unique")
        components = {component.reference: component for component in self.components}
        endpoints: set[str] = set()
        for component in self.components:
            if component.symbol not in SUPPORTED_SYMBOLS:
                raise ValueError(f"symbol is not in the local starter vocabulary; search it with MCP before use: {component.symbol}")
            if not component.value:
                raise ValueError(f"missing value for {component.reference}")
            expected = set(SUPPORTED_SYMBOLS[component.symbol])
            if set(component.pins) != expected:
                raise ValueError(f"{component.reference} pins must be {sorted(expected)}")
            endpoints.update(f"{component.reference}.{pin}" for pin in component.pins)
        net_names: set[str] = set()
        seen_connections: set[str] = set()
        for net in self.nets:
            if not net.name or net.name in net_names:
                raise ValueError(f"net names must be non-empty and unique: {net.name}")
            net_names.add(net.name)
            if len(net.connections) < 1:
                raise ValueError(f"net {net.name} has no connections")
            for connection in net.connections:
                if not PIN_ENDPOINT.fullmatch(connection) or connection not in endpoints:
                    raise ValueError(f"unknown pin endpoint: {connection}")
                if connection in seen_connections:
                    raise ValueError(f"pin appears in more than one net: {connection}")
                seen_connections.add(connection)
        missing = endpoints - seen_connections
        if missing:
            raise ValueError(f"unconnected pins must be placed on a net: {sorted(missing)}")

    def to_manifest(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "components": [component.__dict__ for component in self.components],
            "nets": [{"name": net.name, "connections": list(net.connections)} for net in self.nets],
            "assumptions": list(self.assumptions),
        }
