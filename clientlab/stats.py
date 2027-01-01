"""Summarize a clientlab capture without sampling the host PC or changing the save."""
import argparse
import csv
import math
import re
from collections import defaultdict
from pathlib import Path
from statistics import median
import sys

def stats(rows):
    fps = [int(r["fps"]) for r in rows]
    ticks = sorted(float(r["rolling_mspt"]) for r in rows)
    chunks = max(int(r["loaded_chunks"]) for r in rows)
    entities = max(int(r["entities"]) for r in rows)
    rockets = max(int(r["rockets"]) for r in rows)
    def total(s):
        match = re.search(r"\bT (\d+)\b",s)
        return int(match[1]) if match else 0
    particles = max(total(r["particles"]) for r in rows)
    return [len(rows), min(fps), median(fps), round(median(ticks),2), round(ticks[math.ceil(.95*len(ticks))-1],2),
            chunks, entities, rockets, particles]

def main():
    sys.stdout.reconfigure(encoding="utf-8",errors="replace")
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv",type=Path)
    args=ap.parse_args()
    with args.csv.open(encoding="utf-8-sig") as fp:
        rows=list(csv.DictReader(fp))
    if not rows: raise ValueError("empty telemetry")
    camera=defaultdict(list)
    for row in rows:
        camera[row["camera"]].append(row)
    print("|镜头|样本|最低 FPS|中位 FPS|滚动 MSPT 中位|滚动 MSPT P95|最多区块|最多实体|最多火箭|最多粒子|")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    def show(name, series):
        print("|"+"|".join(map(str,[name,*stats(series)]))+"|")
    show("全程",rows)
    steady=[r for r in rows if r["after_wait"]=="true"]
    if steady: show("加载等待后",steady)
    for key,series in camera.items(): show(key,series)
    print()
    print("约每半秒采样，含传送与加载，截图写入期间暂停采样。游戏限制 60 FPS。")
    print("MSPT 是单人内置服务端给出的每刻滚动平均耗时，以毫秒计。P95 取这些滚动平均值的第 95 百分位。")
    print("实体、火箭、粒子仅计当前客户端追踪的数据，火箭是实体的一部分。各列峰值可能发生在不同时刻。")
if __name__=="__main__": main()
