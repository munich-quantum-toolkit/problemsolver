# Copyright (c) 2023 - 2026 Chair for Design Automation, TUM
# Copyright (c) 2025 - 2026 Munich Quantum Software Company GmbH
# All rights reserved.
#
# SPDX-License-Identifier: MIT
#
# Licensed under the MIT License

from __future__ import annotations

from mqt.problemsolver.tsp import TSP


def test_classical_result_uses_symmetric_distances() -> None:
    tsp = TSP()
    tsp.dist_1_2 = 3
    tsp.dist_1_3 = 2
    tsp.dist_1_4 = 3
    tsp.dist_2_3 = 3
    tsp.dist_2_4 = 5
    tsp.dist_3_4 = 3

    route = [int(city) for city in tsp.get_classical_result()]

    assert sorted(route) == [1, 2, 3, 4]
    distances = {
        (1, 2): 3,
        (1, 3): 2,
        (1, 4): 3,
        (2, 3): 3,
        (2, 4): 5,
        (3, 4): 3,
    }
    cost = 0
    for index, city in enumerate(route):
        next_city = route[(index + 1) % len(route)]
        edge = (min(city, next_city), max(city, next_city))
        cost += distances[edge]
    assert cost == 12


def test_kakuro() -> None:
    tsp = TSP()
    res = tsp.solve(1, 2, 3, 4, 5, 6, quantum_algorithm="QPE", objective_function="shortest_path")
    assert res is not None
    assert res == [3, 1, 2, 4]
    res = tsp.solve(6, 9, 2, 1, 8, 4, quantum_algorithm="QPE", objective_function="shortest_path")
    assert res is not None
    assert res == [4, 1, 2, 3]
