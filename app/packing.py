
from dataclasses import dataclass, field
from itertools import permutations, product

from app.models import Package
from app.box_catalog import BOX_CATALOG, Box


@dataclass(frozen=True)
class Placement:
    """Actual position and dimensions of a package inside a box."""

    package_id: int
    x: float
    y: float
    z: float
    width: float
    height: float
    length: float


@dataclass
class BoxInstance:
    """A box containing packages."""

    box_type: Box
    remaining_weight: float = field(init=False)
    placements: list[Placement] = field(default_factory=list)

    def __post_init__(self):
        self.remaining_weight = self.box_type.max_weight


def get_orientations(package: Package):
    """Return all unique axis-aligned package orientations."""

    dimensions = (
        package.width,
        package.height,
        package.length,
    )

    return sorted(set(permutations(dimensions)))


def placements_overlap(a: Placement, b: Placement) -> bool:
    """Return True when two packages occupy overlapping volume."""

    return (
        a.x < b.x + b.width
        and a.x + a.width > b.x
        and a.y < b.y + b.height
        and a.y + a.height > b.y
        and a.z < b.z + b.length
        and a.z + a.length > b.z
    )


def get_candidate_positions(box: BoxInstance):
    """
    Generate possible positions using the edges of packages
    already placed in the box.
    """

    x_positions = {0}
    y_positions = {0}
    z_positions = {0}

    for placement in box.placements:
        x_positions.add(placement.x + placement.width)
        y_positions.add(placement.y + placement.height)
        z_positions.add(placement.z + placement.length)

    return sorted(
        product(
            x_positions,
            y_positions,
            z_positions,
        ),
        key=lambda position: (
            position[1],
            position[2],
            position[0],
        ),
    )


def find_placement(package: Package, box: BoxInstance):
    """Find a valid position and orientation for a package."""

    if package.weight > box.remaining_weight:
        return None

    for x, y, z in get_candidate_positions(box):
        for width, height, length in get_orientations(package):

            # Check box boundaries.
            if (
                x + width > box.box_type.width
                or y + height > box.box_type.height
                or z + length > box.box_type.length
            ):
                continue

            candidate = Placement(
                package_id=package.id,
                x=x,
                y=y,
                z=z,
                width=width,
                height=height,
                length=length,
            )

            # Check against every previously placed package.
            if any(
                placements_overlap(candidate, existing)
                for existing in box.placements
            ):
                continue

            return candidate

    return None


def place_package(
    package: Package,
    box: BoxInstance,
    placement: Placement,
):
    """Record the package placement and update remaining weight."""

    box.placements.append(placement)
    box.remaining_weight -= package.weight


def build_box_candidate(box_type: Box, packages: list[Package]):
    """
    Simulate packing as many pending packages as possible
    into a new box.
    """

    candidate_box = BoxInstance(box_type=box_type)
    packed_packages = []

    for package in packages:
        placement = find_placement(package, candidate_box)

        if placement is not None:
            place_package(
                package,
                candidate_box,
                placement,
            )
            packed_packages.append(package)

    return candidate_box, packed_packages


def pack_packages(packages: list[Package]) -> int:
    """
    Calculate the number of shipping boxes required.

    Strategy:
    1. Sort packages by descending volume.
    2. Try existing boxes first.
    3. Simulate different new box types.
    4. Prefer a box that accommodates more pending packages.
    5. Break ties by choosing the smaller box.
    """

    if not packages:
        return 0

    pending_packages = sorted(
        packages,
        key=lambda package: (
            package.width * package.height * package.length,
            package.weight,
        ),
        reverse=True,
    )

    box_catalog = sorted(
        BOX_CATALOG,
        key=lambda box: (
            box.width * box.height * box.length,
            box.max_weight,
            box.name,
        ),
    )

    opened_boxes: list[BoxInstance] = []

    while pending_packages:

        current_package = pending_packages[0]

        # First try existing boxes.
        placed_in_existing_box = False

        for box in opened_boxes:
            placement = find_placement(current_package, box)

            if placement is not None:
                place_package(
                    current_package,
                    box,
                    placement,
                )

                pending_packages.pop(0)
                placed_in_existing_box = True
                break

        if placed_in_existing_box:
            continue

        # Simulate each possible new box.
        candidates = []

        for box_type in box_catalog:

            candidate_box, packed_packages = (
                build_box_candidate(
                    box_type,
                    pending_packages,
                )
            )

            if not packed_packages:
                continue

            box_volume = (
                box_type.width
                * box_type.height
                * box_type.length
            )

            score = (
                -len(packed_packages),
                box_volume,
                box_type.name,
            )

            candidates.append(
                (
                    score,
                    candidate_box,
                    packed_packages,
                )
            )

        if not candidates:
            raise ValueError(
                f"Package {current_package.id} cannot fit into "
                "any available box based on its dimensions "
                "and weight."
            )

        # Select the candidate accommodating the most packages.
        candidates.sort(key=lambda item: item[0])

        _, selected_box, packed_packages = candidates[0]

        opened_boxes.append(selected_box)

        # Remove all packages already packed into this box.
        packed_object_ids = {
            id(package)
            for package in packed_packages
        }

        pending_packages = [
            package
            for package in pending_packages
            if id(package) not in packed_object_ids
        ]

    return len(opened_boxes)
