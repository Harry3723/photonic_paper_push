from __future__ import annotations

from photonic_paper_push.openalex import reconstruct_abstract


def test_reconstruct_abstract() -> None:
    inverted = {
        "photonic": [0],
        "tensor": [1],
        "core": [2],
        "accelerator": [3],
    }
    assert reconstruct_abstract(inverted) == "photonic tensor core accelerator"

