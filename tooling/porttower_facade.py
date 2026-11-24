"""Published Port Tower glass dimensions and source-bounded panel layout.

Only the pane module is authoritative. Joint width, opening zones, and balanced
edge pieces are visualization assumptions, not an as-built panel schedule.
유리의 가로·세로 모듈만 공식 치수이며 줄눈과 가장자리 배치는 추정이다.
"""
from math import floor, isfinite

GLASS_WIDTH = 1.375
GLASS_HEIGHT = .875
SOURCE = 'https://chiba-porttower.com/guide.php'
PUBLISHED_COUNT = 5571


def spans(total, glass, gap):
    if not all(isfinite(v) and v > 0 for v in (total, glass, gap)) or total <= gap:
        raise ValueError('Expected a positive facade extent wider than the seam.')
    if total <= glass + gap:
        return [(gap / 2, total - gap / 2)]
    count = max(0, floor((total - 3 * gap) / (glass + gap)))
    edge = (total - count * glass - (count + 2) * gap) / 2
    if edge < gap:
        count -= 1
        edge += (glass + gap) / 2
    start = gap / 2
    result = [(start, start + edge)]
    for index in range(count):
        offset = start + edge + gap + index * (glass + gap)
        result.append((offset, offset + glass))
    result.append((total - start - edge, total - start))
    return result
