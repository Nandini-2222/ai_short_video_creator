
import numpy as np


def matrix(value):
    result = np.asarray(value, dtype=float)

    if result.ndim != 2 or result.size == 0:
        raise ValueError("Nonempty 2D matrix required.")

    if not np.isfinite(result).all():
        raise ValueError("Matrix must contain finite values.")

    return result


def integer(value, minimum=1):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("Integer parameter required.")

    if value < minimum:
        raise ValueError("Parameter below minimum.")

    return value


def multiply(left, right):
    a = matrix(left)
    b = matrix(right)

    if a.shape[1] != b.shape[0]:
        raise ValueError("Incompatible matrix dimensions.")

    output = a @ b
    steps = []

    for i in range(a.shape[0]):
        for j in range(b.shape[1]):
            products = a[i, :] * b[:, j]

            steps.append({
                "position": [i, j],
                "products": products.tolist(),
                "result": float(output[i, j])
            })

    return {
        "operation": "matrix_multiplication",
        "left": a.tolist(),
        "right": b.tolist(),
        "output": output.tolist(),
        "steps": steps
    }


def sliding_window(
    values,
    kernel,
    stride=1,
    padding=0
):
    x = matrix(values)
    k = matrix(kernel)

    stride = integer(stride)
    padding = integer(padding, 0)

    padded = np.pad(x, padding)

    kh, kw = k.shape
    h, w = padded.shape

    if kh > h or kw > w:
        raise ValueError("Kernel exceeds input dimensions.")

    oh = (h - kh) // stride + 1
    ow = (w - kw) // stride + 1

    output = np.zeros((oh, ow))
    steps = []

    for i in range(oh):
        for j in range(ow):
            r = i * stride
            c = j * stride

            patch = padded[r:r+kh, c:c+kw]
            products = patch * k

            value = float(products.sum())
            output[i, j] = value

            steps.append({
                "input_position": [r, c],
                "output_position": [i, j],
                "patch": patch.tolist(),
                "products": products.tolist(),
                "result": value
            })

    return {
        "operation": "cross_correlation",
        "input": x.tolist(),
        "padded_input": padded.tolist(),
        "kernel": k.tolist(),
        "stride": stride,
        "padding": padding,
        "output": output.tolist(),
        "steps": steps
    }


def pool(values, size=2, stride=2, mode="max"):
    x = matrix(values)

    size = integer(size)
    stride = integer(stride)

    if mode not in ("max", "average"):
        raise ValueError("Unsupported pooling mode.")

    h, w = x.shape

    if size > min(h, w):
        raise ValueError("Pooling window exceeds input.")

    oh = (h - size) // stride + 1
    ow = (w - size) // stride + 1

    output = np.zeros((oh, ow))
    steps = []

    for i in range(oh):
        for j in range(ow):
            r = i * stride
            c = j * stride

            patch = x[r:r+size, c:c+size]

            value = float(
                patch.max()
                if mode == "max"
                else patch.mean()
            )

            output[i, j] = value

            steps.append({
                "input_position": [r, c],
                "output_position": [i, j],
                "patch": patch.tolist(),
                "result": value
            })

    return {
        "operation": mode + "_pooling",
        "input": x.tolist(),
        "size": size,
        "stride": stride,
        "output": output.tolist(),
        "steps": steps
    }


def relu(values):
    x = matrix(values)
    return np.maximum(x, 0).tolist()


def softmax(values):
    x = matrix(values)
    shifted = x - x.max(axis=1, keepdims=True)
    exp = np.exp(shifted)

    return (
        exp / exp.sum(axis=1, keepdims=True)
    ).tolist()
