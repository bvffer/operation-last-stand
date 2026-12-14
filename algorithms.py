"""Hand written 2D graphics algorithms used by the game.

Every function here is a direct implementation of the rasterisation and
matrix formulas from the course brief; nothing is delegated to a library.
"""

from math import cos, floor, radians, sin


def dda_line(x1, y1, x2, y2):
    """Digital differential analyser: pixels along the segment (x1,y1)-(x2,y2)."""
    dx = x2 - x1
    dy = y2 - y1
    steps = max(abs(dx), abs(dy))
    if steps == 0:
        return [(round(x1), round(y1))]

    x_step = dx / steps
    y_step = dy / steps
    points = []
    for step in range(steps + 1):
        points.append((round(x1 + step * x_step), round(y1 + step * y_step)))
    return points


def bresenham_line(x1, y1, x2, y2):
    """Integer error Bresenham line for all eight octants."""
    points = []
    dx = abs(x2 - x1)
    dy = abs(y2 - y1)
    sx = 1 if x1 < x2 else -1
    sy = 1 if y1 < y2 else -1
    err = dx - dy
    x, y = x1, y1

    while True:
        points.append((x, y))
        if x == x2 and y == y2:
            break
        error = 2 * err
        if error > -dy:
            err -= dy
            x += sx
        if error < dx:
            err += dx
            y += sy
    return points


def midpoint_circle_points(center_x, center_y, radius):
    """Midpoint circle outline, reflected into the eight octants."""
    radius = floor(radius)
    if radius < 0:
        raise ValueError("radius must be non-negative")
    if radius == 0:
        return [(center_x, center_y)]

    def reflect(x, y):
        return [
            (center_x + x, center_y + y),
            (center_x - x, center_y + y),
            (center_x + x, center_y - y),
            (center_x - x, center_y - y),
            (center_x + y, center_y + x),
            (center_x - y, center_y + x),
            (center_x + y, center_y - x),
            (center_x - y, center_y - x),
        ]

    x = 0
    y = radius
    decision = 1 - radius
    points = set(reflect(x, y))
    while x < y:
        x += 1
        if decision < 0:
            decision += 2 * x + 1
        else:
            y -= 1
            decision += 2 * (x - y) + 1
        points.update(reflect(x, y))
    return sorted(points)


def point_in_circle(px, py, center_x, center_y, radius):
    """Squared distance test: is (px,py) inside the blast circle?"""
    dx = px - center_x
    dy = py - center_y
    return dx * dx + dy * dy <= radius * radius


def quadratic_bezier(p0, p1, p2, t):
    """Bernstein form of a quadratic Bezier curve at parameter t."""
    u = 1.0 - t
    return (
        u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
        u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1],
    )


def cubic_bezier(p0, p1, p2, p3, t):
    """Bernstein form of a cubic Bezier curve at parameter t."""
    u = 1.0 - t
    u2 = u * u
    t2 = t * t
    return (
        u2 * u * p0[0] + 3 * u2 * t * p1[0] + 3 * u * t2 * p2[0] + t2 * t * p3[0],
        u2 * u * p0[1] + 3 * u2 * t * p1[1] + 3 * u * t2 * p2[1] + t2 * t * p3[1],
    )


def translation(tx, ty):
    """3x3 homogeneous translation matrix."""
    return ((1.0, 0.0, tx), (0.0, 1.0, ty), (0.0, 0.0, 1.0))


def rotation(angle_degrees):
    """3x3 rotation matrix; screen y grows downwards, so this turns clockwise."""
    angle = radians(angle_degrees)
    cosine = cos(angle)
    sine = sin(angle)
    return ((cosine, sine, 0.0), (-sine, cosine, 0.0), (0.0, 0.0, 1.0))


def multiply(left, right):
    """Matrix product left x right (order matters)."""
    return tuple(
        tuple(
            sum(left[row][k] * right[k][column] for k in range(3))
            for column in range(3)
        )
        for row in range(3)
    )


def transform_point(matrix, point):
    """Apply a homogeneous matrix to a 2D point, dividing by w."""
    x, y = point
    homogeneous = (x, y, 1.0)
    result = tuple(
        sum(matrix[row][column] * homogeneous[column] for column in range(3))
        for row in range(3)
    )
    return (result[0] / result[2], result[1] / result[2])
