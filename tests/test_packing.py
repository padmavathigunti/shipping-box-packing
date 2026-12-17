
import pytest

from app.models import Package
from app.packing import (
    Placement,
    pack_packages,
    placements_overlap,
)


def test_empty_package_list():
    assert pack_packages([]) == 0


def test_single_small_package():
    packages = [
        Package(
            id=1,
            width=10,
            height=10,
            length=10,
            weight=5,
        )
    ]

    assert pack_packages(packages) == 1


def test_multiple_small_packages_share_one_box():
    packages = [
        Package(id=1, width=10, height=10, length=10, weight=5),
        Package(id=2, width=20, height=10, length=10, weight=10),
        Package(id=3, width=15, height=10, length=10, weight=15),
    ]

    assert pack_packages(packages) == 1


def test_package_fits_after_rotation():
    packages = [
        Package(
            id=1,
            width=200,
            height=100,
            length=100,
            weight=100,
        )
    ]

    assert pack_packages(packages) == 1



def test_two_packages_fit_in_larger_box():
    packages = [
        Package(id=1, width=150, height=150, length=150, weight=100),
        Package(id=2, width=150, height=150, length=150, weight=100),
    ]

    assert pack_packages(packages) == 1



def test_two_packages_requiring_full_box_need_two_boxes():
    packages = [
        Package(id=1, width=300, height=400, length=300, weight=100),
        Package(id=2, width=300, height=400, length=300, weight=100),
    ]

    assert pack_packages(packages) == 2



def test_package_too_large_raises_error():
    packages = [
        Package(
            id=1,
            width=500,
            height=500,
            length=500,
            weight=100,
        )
    ]

    with pytest.raises(ValueError, match="Package 1"):
        pack_packages(packages)


def test_package_exceeds_weight_limit():
    packages = [
        Package(
            id=1,
            width=10,
            height=10,
            length=10,
            weight=4000,
        )
    ]

    with pytest.raises(ValueError, match="Package 1"):
        pack_packages(packages)



def test_overlapping_packages_are_detected():
    package_a = Placement(
        package_id=1,
        x=0, y=0, z=0,
        width=50, height=50, length=50,
    )

    package_b = Placement(
        package_id=2,
        x=25, y=25, z=25,
        width=50, height=50, length=50,
    )

    assert placements_overlap(package_a, package_b) is True


def test_packages_touching_edges_do_not_overlap():
    package_a = Placement(
        package_id=1,
        x=0, y=0, z=0,
        width=50, height=50, length=50,
    )

    package_b = Placement(
        package_id=2,
        x=50, y=0, z=0,
        width=50, height=50, length=50,
    )

    assert placements_overlap(package_a, package_b) is False


def test_package_exactly_fits_box_a():
    packages = [
        Package(
            id=1,
            width=150,
            height=150,
            length=150,
            weight=100,
        )
    ]

    assert pack_packages(packages) == 1



def test_two_packages_use_larger_box_when_combined_weight_exceeds_small_box():
    packages = [
        Package(
            id=1,
            width=10,
            height=10,
            length=10,
            weight=600,
        ),
        Package(
            id=2,
            width=10,
            height=10,
            length=10,
            weight=600,
        ),
    ]

    assert pack_packages(packages) == 1



def test_package_exactly_at_maximum_weight():
    packages = [
        Package(
            id=1,
            width=10,
            height=10,
            length=10,
            weight=1000,
        )
    ]

    assert pack_packages(packages) == 1
