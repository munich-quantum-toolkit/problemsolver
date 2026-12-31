# Copyright (c) 2023 - 2026 Chair for Design Automation, TUM
# Copyright (c) 2025 - 2026 Munich Quantum Software Company GmbH
# All rights reserved.
#
# SPDX-License-Identifier: MIT
#
# Licensed under the MIT License

from __future__ import annotations

import pytest
from qiskit import QuantumCircuit
from qiskit.circuit import Parameter

from mqt.problemsolver.partial_compiler.qaoa import QAOA


def test_qaoa_init() -> None:
    q = QAOA(num_qubits=4, repetitions=3, sample_probability=0.5)
    assert isinstance(q.qc, QuantumCircuit)
    assert isinstance(q.qc_baseline, QuantumCircuit)
    assert isinstance(q.qc_compiled, QuantumCircuit)
    assert isinstance(q.to_be_removed_gates_indices, list)


@pytest.mark.parametrize("satellite_use_case", [False, True])
def test_compile_qc(satellite_use_case: bool) -> None:
    q = QAOA(num_qubits=4, repetitions=3, sample_probability=0.5, satellite_use_case=satellite_use_case)
    qc_baseline_compiled = q.compile_qc(baseline=True, opt_level=2)
    assert isinstance(qc_baseline_compiled, QuantumCircuit)
    if satellite_use_case:
        assert qc_baseline_compiled.parameters == q.qc_baseline.parameters
    qc_baseline_compiled = q.compile_qc(baseline=False, opt_level=2)
    assert isinstance(qc_baseline_compiled, QuantumCircuit)


def test_get_to_be_checked_gates() -> None:
    q = QAOA(num_qubits=4, repetitions=3, sample_probability=0.5)
    indices = q.get_to_be_removed_gate_indices()
    assert isinstance(indices, list)


@pytest.mark.parametrize(("satellite_use_case", "repetitions"), [(False, 1), (True, 3)])
def test_check_gates(satellite_use_case: bool, repetitions: int) -> None:
    q = QAOA(num_qubits=2, repetitions=repetitions, sample_probability=0.0, satellite_use_case=satellite_use_case)
    compiled_qc = q.remove_unnecessary_gates(
        qc=q.qc_compiled.copy(),
        optimize_swaps=False,
    )
    assert isinstance(compiled_qc, QuantumCircuit)
    assert len(compiled_qc.data) == len(q.qc_compiled.data) - repetitions
    assert compiled_qc.parameters == q.qc_baseline.parameters


def test_qaoa_init_satellite() -> None:
    s = QAOA(num_qubits=4, repetitions=3, sample_probability=0.5, satellite_use_case=True)
    assert isinstance(s.qc, QuantumCircuit)
    assert isinstance(s.qc_baseline, QuantumCircuit)
    assert isinstance(s.qc_compiled, QuantumCircuit)
    assert isinstance(s.to_be_removed_gates_indices, list)
    assert isinstance(s.remove_pairs, list)


def test_create_model_from_pair_list() -> None:
    s = QAOA(num_qubits=2, repetitions=1, sample_probability=1.0, satellite_use_case=True)
    assert s.create_model_from_pair_list() is not None


@pytest.mark.parametrize(("name", "factor"), [("qubit_0_rep_1", -4.0), ("qubit_1_rep_0", -9.0)])
def test_apply_factors_uses_qubit_index(name: str, factor: float) -> None:
    # In the path 0-1-2, qubit 1 has two conflicts and qubit 0 has one, so their fields differ.
    q = QAOA(num_qubits=3, sample_probability=1.0, considered_following_qubits=1, satellite_use_case=True)
    param = Parameter(name)
    qc = QuantumCircuit(1)
    qc.rz(param, 0)
    bound = q.apply_factors_to_qc(qc).assign_parameters({param: 1.0})
    assert bound.data[0].operation.params[0] == pytest.approx(factor)
