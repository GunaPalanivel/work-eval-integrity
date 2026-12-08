"""Tiny image loader and deterministic bright-component detector."""

from pathlib import Path

from .model import Box, Detection, Frame


def load_pgm(path: str | Path, source_id: str, sequence: int) -> Frame:
    tokens: list[str] = []
    for line in Path(path).read_text(encoding="ascii").splitlines():
        tokens.extend(line.split("#", 1)[0].split())
    if len(tokens) < 4 or tokens[0] != "P2":
        raise ValueError("expected an ASCII P2 PGM image")
    width, height, maximum = map(int, tokens[1:4])
    values = [int(value) for value in tokens[4:]]
    if maximum != 255 or len(values) != width * height:
        raise ValueError("invalid PGM dimensions or maximum")
    pixels = tuple(
        tuple(values[offset : offset + width])
        for offset in range(0, len(values), width)
    )
    return Frame(source_id, sequence, pixels)


def detect(frame: Frame, threshold: int = 200) -> tuple[Detection, ...]:
    """Return one bounding box per 4-connected bright component."""

    height = len(frame.pixels)
    width = len(frame.pixels[0])
    unseen = {
        (x, y)
        for y, row in enumerate(frame.pixels)
        for x, value in enumerate(row)
        if value >= threshold
    }
    boxes: list[Box] = []
    while unseen:
        start = min(unseen, key=lambda point: (point[1], point[0]))
        unseen.remove(start)
        component = {start}
        pending = [start]
        while pending:
            x, y = pending.pop()
            for neighbor in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                nx, ny = neighbor
                if 0 <= nx < width and 0 <= ny < height and neighbor in unseen:
                    unseen.remove(neighbor)
                    component.add(neighbor)
                    pending.append(neighbor)
        xs = [point[0] for point in component]
        ys = [point[1] for point in component]
        boxes.append(
            Box(min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1)
        )
    return tuple(
        Detection(box) for box in sorted(boxes, key=lambda box: (box.y, box.x))
    )
