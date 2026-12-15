import math


DNA_BASE_PAIRS = {
    "A": "T",
    "T": "A",
    "C": "G",
    "G": "C",
}


def validate_dna_sequence(sequence):

    if not isinstance(sequence, str):
        raise TypeError("DNA sequence must be a string.")

    sequence = sequence.strip().upper()

    if not sequence:
        raise ValueError("DNA sequence cannot be empty.")

    if any(base not in DNA_BASE_PAIRS for base in sequence):
        raise ValueError("Invalid DNA nucleotide.")

    return sequence


def complementary_dna(sequence):

    sequence = validate_dna_sequence(sequence)

    return "".join(
        DNA_BASE_PAIRS[base]
        for base in sequence
    )


def reverse_complement(sequence):

    return complementary_dna(sequence)[::-1]


def simulate_dna_replication(sequence):

    original = validate_dna_sequence(sequence)
    complement = complementary_dna(original)

    return {
        "original_strands": [
            original,
            complement,
        ],
        "daughter_molecules": [
            {
                "original_strand": original,
                "new_strand": complement,
            },
            {
                "original_strand": complement,
                "new_strand": original,
            },
        ],
        "replication_type": "semi_conservative",
        "additional_ai_calls": 0,
    }


def calculate_orbital_position(
    radius,
    angular_velocity,
    time,
    phase=0.0,
):

    values = (
        radius,
        angular_velocity,
        time,
        phase,
    )

    if not all(math.isfinite(value) for value in values):
        raise ValueError("Invalid orbital parameters.")

    if radius <= 0:
        raise ValueError("Radius must be positive.")

    angle = angular_velocity * time + phase

    return (
        radius * math.cos(angle),
        radius * math.sin(angle),
        0.0,
    )


def calculate_gear_speed(
    driver_teeth,
    driven_teeth,
    driver_rpm,
):

    for teeth in (driver_teeth, driven_teeth):

        if (
            isinstance(teeth, bool)
            or not isinstance(teeth, int)
            or teeth <= 0
        ):
            raise ValueError(
                "Gear teeth must be positive integers."
            )

    if not math.isfinite(driver_rpm):
        raise ValueError("Invalid rotational speed.")

    return -driver_rpm * driver_teeth / driven_teeth


def calculate_projectile_position(
    speed,
    angle_degrees,
    time,
    gravity=9.81,
):

    values = (
        speed,
        angle_degrees,
        time,
        gravity,
    )

    if not all(math.isfinite(value) for value in values):
        raise ValueError("Invalid projectile parameters.")

    if speed < 0 or time < 0 or gravity <= 0:
        raise ValueError("Invalid projectile parameters.")

    angle = math.radians(angle_degrees)

    x = speed * math.cos(angle) * time

    y = (
        speed * math.sin(angle) * time
        - 0.5 * gravity * time ** 2
    )

    return x, y