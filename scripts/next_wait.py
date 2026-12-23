"""다음 게시 예정 시각까지 남은 초를 출력한다. 기다릴 게시물이 없거나 너무 멀면 아무것도 출력하지 않는다.
사용: python scripts/next_wait.py <최대로 기다릴 수 있는 초>"""
from __future__ import annotations

import sys

from common import iter_posts, load_config, now_kst, publish_time


def seconds_to_next(limit: float, now=None):
    cfg, now = load_config(), now or now_kst()
    left = [(publish_time(p, cfg) - now).total_seconds() for _, p in iter_posts() if p.get("status") == "ready"]
    left = [s for s in left if 0 < s <= limit]
    return int(min(left)) + 5 if left else None


if __name__ == "__main__":
    s = seconds_to_next(float(sys.argv[1]))
    if s is not None:
        print(s)
