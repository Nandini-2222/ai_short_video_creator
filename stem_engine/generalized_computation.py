
import math

def finite(value):
    value = float(value)
    if not math.isfinite(value):
        raise ValueError("Expected finite value")
    return value

def positive(value):
    value = finite(value)
    if value <= 0:
        raise ValueError("Expected positive value")
    return value

def proportional_transfer(input_value, input_scale, output_scale):
    input_value = finite(input_value)
    input_scale = positive(input_scale)
    output_scale = positive(output_scale)
    ratio = output_scale / input_scale
    return {
        "ratio": ratio,
        "input": input_value,
        "output": input_value * ratio
    }

def planar_chain(lengths, angles):
    if not lengths or len(lengths) != len(angles):
        raise ValueError("Each link requires one joint angle")

    x = y = theta = 0.0
    points = [(x, y)]

    for length, angle in zip(lengths, angles):
        theta += math.radians(finite(angle))
        length = positive(length)
        x += length * math.cos(theta)
        y += length * math.sin(theta)
        points.append((x, y))

    return {
        "joint_positions": points,
        "end_effector": points[-1],
        "angle_convention": "relative_joint_degrees"
    }

def beam_reactions(span, loads):
    span = positive(span)
    total = moment = 0.0

    for position, force in loads:
        position = finite(position)
        force = finite(force)

        if not 0 <= position <= span:
            raise ValueError("Load outside beam")

        if force < 0:
            raise ValueError("Expected downward load")

        total += force
        moment += force * position

    right = moment / span
    left = total - right

    return {
        "left_reaction": left,
        "right_reaction": right,
        "total_load": total,
        "force_residual": left + right - total,
        "moment_residual": right * span - moment
    }

def dynamic_pressure(density, velocity):
    density = positive(density)
    velocity = finite(velocity)
    return 0.5 * density * velocity ** 2

def pressure_difference(density, velocity_a, velocity_b):
    return (
        dynamic_pressure(density, velocity_b)
        - dynamic_pressure(density, velocity_a)
    )

def flux_rate(turns, initial_flux, final_flux, duration):
    turns = positive(turns)

    if not turns.is_integer():
        raise ValueError("Turns must be an integer")

    duration = positive(duration)
    change = finite(final_flux) - finite(initial_flux)

    return {
        "flux_change": change,
        "induced_emf": -turns * change / duration
    }

def osmotic_pressure(concentration, temperature, factor=1):
    concentration = finite(concentration)

    if concentration < 0:
        raise ValueError("Negative concentration")

    return (
        positive(factor) * concentration
        * 8.314462618 * positive(temperature)
    )
