"""Collection marker and container subclasses.

:class:`Collection` is an :class:`Element` whose primary purpose is grouping
other elements. It is **not** a :class:`Node`; collections aren't graph
vertices, just organizational/logical groupings. Collection shares the
``members`` and ``tz`` field shape with Node, but the semantics differ:
``isinstance(x, Node)`` on a Portfolio should return False.

Concrete subclasses carry no additional fields; they distinguish a Portfolio
from a Site at the type level for serialization / introspection / UI.

Conventions:

* ``Portfolio``: trading/asset aggregate. Typically no geometry.
* ``Site``: a geographic site containing assets. Typically a ``Point`` geometry.
* ``MultiSite``: group of sites.
* ``Region``: a named geographic region with a ``Polygon`` / ``MultiPolygon``
  geometry. (Distinct from :class:`Area`: regions are not bound to a market /
  administrative scope.)
* ``EnergyCommunity``: members share resources/balance.
* ``VirtualPowerPlant``: traded flexibility aggregate.
"""

import datetime
from dataclasses import dataclass
from typing import ClassVar

from energydatamodel.edge import Edge
from energydatamodel.element import Element, infra
from energydatamodel.reference import Reference


@dataclass(repr=False, kw_only=True)
class Collection(Element):
    """An Element whose primary purpose is grouping other Elements.

    Not a :class:`Node`: collections are organizational groupings, not graph
    vertices. Carries ``members`` and ``tz`` (same shape as Node, different
    semantics).

    ``MEMBERS_ARE_EDGES`` picks the membership semantic a persistence layer
    should apply. ``False`` (Collection, Site, Region): **containment** —
    members are children that live and die with the container. ``True``
    (:class:`Aggregate` subclasses): **association** — members are linked by
    :class:`Membership` edges, exist independently, and may belong to many
    aggregates.
    """

    MEMBERS_ARE_EDGES: ClassVar[bool] = False

    members: list[Element] = infra(default_factory=list, children=True)
    tz: datetime.tzinfo | None = infra(default=None)

    def children(self) -> list:
        return list(self.members)

    def add_child(self, obj: Element) -> None:
        if not isinstance(obj, Element):
            raise TypeError(f"{type(self).__name__} only accepts Element children, got {type(obj).__name__}")
        self.members.append(obj)


@dataclass(repr=False, kw_only=True)
class Membership(Edge):
    """Directed membership edge: aggregate --member--> element.

    The structural edge behind :class:`Aggregate` members. Distinct from
    containment (``parent_uuid`` hierarchies): a Membership target exists
    independently of the aggregate and may belong to many of them.
    """


@dataclass(repr=False, kw_only=True)
class Aggregate(Collection):
    """A Collection whose members are ASSOCIATIONS, not containment children.

    ``members`` may mix full :class:`Element` objects ("create this, then
    link it") with :class:`Reference` objects ("link this already-existing
    element by uuid"). A persistence layer stores each membership as a
    :class:`Membership` edge; deleting the aggregate severs the edges and
    never deletes the members.
    """

    MEMBERS_ARE_EDGES: ClassVar[bool] = True

    members: list[Element | Reference] = infra(default_factory=list, children=True)  # type: ignore[assignment]

    def children(self) -> list:
        # References point at externally-existing elements — not walkable children.
        return [m for m in self.members if isinstance(m, Element)]

    def add_child(self, obj: Element | Reference) -> None:
        if not isinstance(obj, (Element, Reference)):
            raise TypeError(
                f"{type(self).__name__} only accepts Element or Reference members, got {type(obj).__name__}"
            )
        self.members.append(obj)


@dataclass(repr=False, kw_only=True)
class Portfolio(Aggregate):
    """A trading/asset portfolio aggregate."""


@dataclass(repr=False, kw_only=True)
class Site(Collection):
    """A geographic site containing one or more assets."""


@dataclass(repr=False, kw_only=True)
class MultiSite(Aggregate):
    """An aggregate of multiple sites."""


@dataclass(repr=False, kw_only=True)
class Region(Collection):
    """A named geographic region: typically backed by a Polygon geometry.

    Distinct from :class:`Area`: a Region is not labeled by market or
    administrative scope; it's a freeform geographic grouping.
    """


@dataclass(repr=False, kw_only=True)
class EnergyCommunity(Aggregate):
    """An energy community: members share resources/balance."""


@dataclass(repr=False, kw_only=True)
class VirtualPowerPlant(Aggregate):
    """A virtual power plant: traded flexibility aggregate."""
