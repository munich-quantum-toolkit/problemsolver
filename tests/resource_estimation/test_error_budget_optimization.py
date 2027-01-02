# Copyright (c) 2023 - 2026 Chair for Design Automation, TUM
# Copyright (c) 2025 - 2026 Munich Quantum Software Company GmbH
# All rights reserved.
#
# SPDX-License-Identifier: MIT
#
# Licensed under the MIT License

from __future__ import annotations

from collections import OrderedDict

import pytest

from mqt.problemsolver.resource_estimation.error_budget_optimization import evaluate, generate_data, train


@pytest.mark.parametrize("benchmark", ["qft", "ae"])
def test_error_budget_optimization(benchmark: str) -> None:
    total_error_budget = 0.1
    benchmarks_and_sizes = [(benchmark, [3, 4, 5])]
    data = generate_data(
        total_error_budget=total_error_budget,
        number_of_randomly_generated_distributions=10,
        benchmarks_and_sizes=benchmarks_and_sizes,
    )
    assert len(data) == 3
    assert [row["numQubits"] for row in data] == [3, 4, 5]
    for row in data:
        assert row["logical"] + row["t_states"] + row["rotations"] == pytest.approx(total_error_budget)
    model, x_test, y_test = train(data)
    y_pred = model.predict(x_test)
    assert len(evaluate(x_test, y_pred, total_error_budget)) == len(x_test)
    assert len(evaluate(x_test, y_test, total_error_budget)) == len(x_test)


def test_generate_data_rejects_non_positive_distributions() -> None:
    counts = OrderedDict({
        "numQubits": 3,
        "tCount": 3,
        "rotationCount": 1,
        "rotationDepth": 1,
        "cczCount": 0,
        "ccixCount": 0,
        "measurementCount": 0,
    })
    with pytest.raises(ValueError, match="num_iterations must be at least 1"):
        generate_data(
            total_error_budget=0.1,
            number_of_randomly_generated_distributions=0,
            logical_counts=[counts],
        )
