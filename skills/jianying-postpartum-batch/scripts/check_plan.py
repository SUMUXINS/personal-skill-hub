#!/usr/bin/env python3
"""Validate placement timecodes and local library references without editing files."""

import argparse
import csv
import re
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path
from unicodedata import normalize


FIELDS = (
    "视频ID", "入点", "出点", "轨道", "口播依据", "素材相对路径",
    "文字内容", "剪映预设", "动画或特效", "素材入点秒", "状态", "备注",
)
STATES = ("可套用", "待补", "待确认")
TRACKS = {"B-roll", "花字", "特效", "音效", "配乐"}
TIMECODE = re.compile(r"([0-9]{2}):([0-5][0-9]):([0-5][0-9])[.]([0-9]{3})")


def read_csv(path, required):
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        headers = reader.fieldnames or []
        missing = set(required) - set(headers)
        if missing or len(headers) != len(set(headers)):
            raise ValueError(f"{path.name} 的表头有缺项或重复列：{', '.join(sorted(missing))}")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{path.name} 第 {reader.line_num} 行的列数与表头不符")
            yield reader.line_num, {key: value.strip() for key, value in row.items()}


def nfc(value):
    return normalize("NFC", value)


def parse_time(value):
    match = TIMECODE.fullmatch(value)
    if not match:
        raise ValueError(f"时间应为 HH:MM:SS.mmm：{value}")
    hours, minutes, seconds, millis = map(int, match.groups())
    return (((hours * 60) + minutes) * 60 + seconds) * 1000 + millis


def load_library(root):
    if not root.is_dir():
        raise ValueError(f"找不到素材库：{root}")
    paths = {}
    video_index = root / "B-roll 索引.csv"
    if video_index.exists():
        for _, row in read_csv(video_index, ("素材路径",)):
            paths[nfc(row["素材路径"])] = "B-roll"
    audio_index = root / "03 音效与配乐" / "音频索引.csv"
    if audio_index.exists():
        for _, row in read_csv(audio_index, ("文件", "类型")):
            paths[nfc(row["文件"])] = row["类型"]
    preset_dir = root / "02 花字与包装" / "剪映文字预设"
    presets = {nfc(path.stem) for path in preset_dir.glob("*.textpreset")
               if path.is_file() and path.stat().st_size}
    return paths, presets


def validate_row(row, library, paths, presets):
    if not row["视频ID"] or not row["口播依据"]:
        raise ValueError("缺少视频 ID 或口播依据")
    track, status = row["轨道"], row["状态"]
    if track not in TRACKS or status not in STATES:
        raise ValueError(f"轨道或状态无效：{track} / {status}")

    start, end = row["入点"], row["出点"]
    if start or end:
        if parse_time(start) >= parse_time(end):
            raise ValueError("出点必须晚于入点")
    elif status == "可套用":
        raise ValueError("可套用行需要目标时间线的入点和出点")
    if status != "可套用":
        if not row["备注"]:
            raise ValueError("待确认或待补行需要注明原因")
        return

    if track == "花字":
        if not row["文字内容"] or nfc(row["剪映预设"]) not in presets:
            raise ValueError(f"缺少花字文案或找不到预设：{row['剪映预设']}")
        return

    if track == "特效":
        if not row["动画或特效"]:
            raise ValueError("特效行需要填写剪映里的名称")
        return

    ref = nfc(row["素材相对路径"])
    relative_path = Path(ref)
    if relative_path.is_absolute() or ".." in relative_path.parts or paths.get(ref) != track:
        raise ValueError(f"素材未在对应索引登记：{ref}")
    media = (library / relative_path).resolve()
    if not media.is_relative_to(library) or not media.is_file() or not media.stat().st_size:
        raise ValueError(f"本机素材缺失或不可用：{ref}")
    try:
        offset = Decimal(row["素材入点秒"])
    except InvalidOperation:
        raise ValueError("素材入点秒应填写数字，文件开头填 0") from None
    if not offset.is_finite() or offset < 0:
        raise ValueError("素材入点秒应是大于或等于 0 的有限数字")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--library", type=Path, required=True)
    args = parser.parse_args()
    library = args.library.expanduser().resolve()
    counts = Counter()
    errors = []
    try:
        paths, presets = load_library(library)
        for line, row in read_csv(args.plan, FIELDS):
            try:
                validate_row(row, library, paths, presets)
            except ValueError as error:
                errors.append(f"第 {line} 行（{row['视频ID']}） {error}")
            else:
                counts[row["状态"]] += 1
    except (OSError, ValueError, csv.Error) as error:
        errors.append(str(error))
    if not counts and not errors:
        errors.append("清单没有任何条目")
    if errors:
        parser.exit(1, "\n".join(errors) + "\n")
    print("通过校验，" + "，".join(f"{state} {counts[state]} 行" for state in STATES))


if __name__ == "__main__":
    main()
