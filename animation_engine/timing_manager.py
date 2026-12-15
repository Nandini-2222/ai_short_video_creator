
import math


class AnimationTimingManager:

    def __init__(
        self,
        total_duration,
        fps=30,
        reserve_frames=2,
    ):

        self.total_duration = float(total_duration)
        self.fps = float(fps)

        if (
            not math.isfinite(self.total_duration)
            or self.total_duration <= 0
        ):
            raise ValueError("Invalid animation duration.")

        if not math.isfinite(self.fps) or self.fps <= 0:
            raise ValueError("Invalid frame rate.")

        self.frame_duration = 1 / self.fps

        self.available_frames = (
            math.floor(self.total_duration * self.fps)
            - reserve_frames
        )

        if self.available_frames <= 0:
            raise ValueError("Animation budget is too short.")

    def allocate(self, weights):

        if not weights:
            raise ValueError("Animation phases are required.")

        if any(
            not math.isfinite(float(weight))
            or float(weight) <= 0
            for weight in weights.values()
        ):
            raise ValueError("Invalid animation weights.")

        phase_count = len(weights)

        if self.available_frames < phase_count:
            raise ValueError(
                "Insufficient frames for animation phases."
            )

        remaining = self.available_frames - phase_count
        total_weight = sum(weights.values())

        allocations = {}
        fractions = {}

        for name, weight in weights.items():

            exact = remaining * weight / total_weight
            whole = math.floor(exact)

            allocations[name] = 1 + whole
            fractions[name] = exact - whole

        unused = (
            self.available_frames
            - sum(allocations.values())
        )

        ordered = sorted(
            fractions,
            key=fractions.get,
            reverse=True,
        )

        for name in ordered[:unused]:
            allocations[name] += 1

        return {
            name: frames / self.fps
            for name, frames in allocations.items()
        }
