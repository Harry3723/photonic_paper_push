from __future__ import annotations

ALLOWED_SOURCES = (
    {"name": "Science", "id": "https://openalex.org/S3880285"},
    {"name": "Science Advances", "id": "https://openalex.org/S2737427234"},
    {"name": "Science Robotics", "id": "https://openalex.org/S4210213233"},
    {"name": "Nature", "id": "https://openalex.org/S137773608"},
    {"name": "Nature Communications", "id": "https://openalex.org/S64187185"},
    {"name": "Nature Photonics", "id": "https://openalex.org/S120392215"},
    {"name": "Optica", "id": "https://openalex.org/S4210197940"},
    {"name": "Optics Letters", "id": "https://openalex.org/S134390580"},
    {"name": "Optics Express", "id": "https://openalex.org/S178776955"},
    {"name": "Nanophotonics", "id": "https://openalex.org/S2737520951"},
    {"name": "Journal of Lightwave Technology", "id": "https://openalex.org/S2307745"},
)

SEARCH_TERMS = (
    "photonic tensor core",
    "photonic accelerator",
    "photonic AI acceleration",
    "optical matrix multiplication",
    "matrix-vector multiplication photonic",
    "photonic neural network",
    "optical neural network",
    "analog photonic computing",
    "integrated photonic",
    "on-chip optical computing",
    "silicon photonic computing",
)

POSITIVE_TERMS = {
    "strong": {
        "photonic tensor core": 6.0,
        "tensor processing core": 4.5,
        "photonic accelerator": 5.5,
        "photonic ai acceleration": 5.5,
        "optical matrix multiplication": 5.0,
        "matrix-vector multiplication": 4.5,
        "analog photonic computing": 5.0,
        "photonic neural network": 5.0,
        "optical neural network": 5.0,
        "photonic in-memory computing": 5.0,
    },
    "integration": {
        "integrated photonic": 3.0,
        "photonic integrated circuit": 3.5,
        "silicon photonic": 3.0,
        "thin-film lithium niobate": 3.0,
        "lithium niobate": 2.0,
        "on-chip": 2.0,
        "single-chip": 2.0,
        "monolithic": 1.5,
        "programmable photonic processor": 2.0,
    },
    "compute_ai": {
        "ai accelerator": 3.5,
        "artificial intelligence": 2.5,
        "inference": 2.5,
        "training": 2.0,
        "tensor": 1.5,
        "neural network": 2.0,
        "deep neural network": 2.5,
        "reservoir computing": 1.5,
        "analog computing": 2.5,
        "compute": 1.0,
    },
    "hardware": {
        "mzi": 1.0,
        "mach-zehnder": 1.0,
        "phase shifter": 1.0,
        "microring": 1.0,
        "modulator": 1.0,
        "coherent photonic processor": 1.5,
        "reconfigurable photonic": 1.5,
    },
}

NEGATIVE_TERMS = {
    "quantum": 4.0,
    "telecom": 3.0,
    "communication": 2.5,
    "wireless": 2.5,
    "terahertz": 2.5,
    "radio access": 3.0,
    "solar": 4.0,
    "photocatal": 4.0,
    "microscopy": 3.0,
    "fluorescence": 3.0,
    "biomedical": 3.0,
    "medical": 3.0,
    "sensing": 2.0,
}

RELEVANT_TOPICS = (
    "neural networks and reservoir computing",
    "photonic and optical devices",
    "advanced photonic communication systems",
)

