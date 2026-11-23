#!/usr/bin/env python3
"""dashboard/state.json のニュースピックを追跡対象企業ごとの Markdown に書き出す。

使い方: python3 scripts/build_company_md.py
出力先: companies/<slug>.md と companies/README.md(索引)
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
STATE = ROOT / "dashboard" / "state.json"
OUT = ROOT / "companies"

# (ファイル名, 表示名, 説明, マッチキーワード)
COMPANIES = [
    ("kocel", "KOCEL(共享装備・共享集団/共享新材料含む)", "中国・寧夏の鋳造/砂型3DP大手", ["KOCEL", "共享装備", "共享装备", "共享集団", "共享集团", "共享新材料"]),
    ("amsky", "AMSKY(愛司凱/爱司凯、300521)", "中国の砂型3Dプリンターメーカー", ["AMSKY", "Amsky", "愛司凱", "爱司凯"]),
    ("fhzl", "峰华卓立(FHZL、834914)", "中国の砂型3Dプリンターメーカー", ["峰华卓立", "峰華卓立", "FHZL"]),
    ("sandy-technology", "北京三帝(三帝科技/SANDY Technology)", "中国の砂型・金属BJ 3Dプリンターメーカー", ["三帝", "SANDY Technology", "3DPTEK"]),
    ("exone-voxeljet", "ExOne / voxeljet", "砂型バインダージェット3Dプリンター大手(2026年に法人統合)", ["ExOne", "voxeljet", "Voxeljet"]),
    ("cmet", "CMET", "日本の砂型積層造形装置メーカー", ["CMET"]),
    ("gun-ei-chemical", "群栄化学", "日本の鋳造用フェノール樹脂メーカー", ["群栄化学", "群栄", "Gun Ei"]),
    ("tochu", "トウチュウ", "日本の鋳物砂・鋳造用バインダーメーカー", ["トウチュウ"]),
    ("kobe-rikagaku", "神戸理化学", "日本の鋳造用バインダー・副資材メーカー", ["神戸理化学"]),
    ("shengquan", "聖泉集団(济南圣泉)", "中国の鋳造用フラン樹脂大手", ["聖泉", "圣泉", "Shengquan"]),
    ("suzhou-xingye", "蘇州興業(興業股份、603928)", "中国の鋳造用フラン樹脂メーカー", ["蘇州興業", "苏州兴业", "興業股份", "兴业股份"]),
    ("shandong-yongchuang", "山東永創", "中国の鋳造用材料メーカー", ["永創", "永创"]),
    ("ruihai", "山東瑞海新材料(瑞海集団)", "中国の鋳造用材料メーカー", ["瑞海"]),
    ("hangzhou-tianyu", "杭州天宇化工", "中国の鋳造用化学品メーカー", ["天宇化工"]),
    ("ask-chemicals", "ASK Chemicals", "ドイツの鋳造用化学品大手", ["ASK Chemicals"]),
    ("huettenes-albertus", "Hüttenes-Albertus", "ドイツの鋳造用化学品大手", ["Hüttenes", "Huettenes", "フュッテネス"]),
    ("foseco-vesuvius", "FOSECO(Vesuvius)", "鋳造用消耗品大手FOSECOと親会社Vesuvius plc", ["FOSECO", "Foseco", "フォセコ", "Vesuvius", "ベスビウス"]),
]


def main():
    state = json.loads(STATE.read_text(encoding="utf-8"))
    articles = sorted(state["articles"], key=lambda a: a["published_date"], reverse=True)
    OUT.mkdir(exist_ok=True)
    index_rows = []

    for slug, name, desc, keys in COMPANIES:
        hits = [a for a in articles
                if any(k in a["title"] or k in a["summary"] for k in keys)]
        lines = [
            f"# {name}",
            "",
            f"> {desc}",
            "",
            f"- 掲載ニュース数: **{len(hits)}件**",
            f"- データ元: `dashboard/state.json`(最終確認 {state.get('last_checked', '-')})",
            f"- ダッシュボード: {state.get('dashboard_url', '-')}",
            "",
            "## ニュースピック(新しい順)",
            "",
        ]
        if not hits:
            lines.append("_現時点で該当するニュースピックはありません。_")
            lines.append("")
        for a in hits:
            cat = "A 砂型3DP" if a["category"] == "A" else "B 業界一般"
            listed = a.get("first_listed_date") or a.get("first_seen")
            lines += [
                f"### {a['published_date']} [{a['title']}]({a['url']})",
                "",
                f"- 出典: {a['source']}",
                f"- カテゴリ: {cat}" + (f" ・ 掲載日: {listed}" if listed else ""),
                "",
                a["summary"],
                "",
            ]
        (OUT / f"{slug}.md").write_text("\n".join(lines), encoding="utf-8")
        latest = hits[0]["published_date"] if hits else "-"
        index_rows.append(f"| [{name}]({slug}.md) | {len(hits)} | {latest} |")

    index = [
        "# 追跡対象企業ニュースピック",
        "",
        f"`dashboard/state.json` の記事(最終確認 {state.get('last_checked', '-')})を企業別に振り分けたものです。",
        "再生成: `python3 scripts/build_company_md.py`",
        "",
        "| 企業 | 件数 | 最新記事 |",
        "|---|---:|---|",
        *index_rows,
        "",
    ]
    (OUT / "README.md").write_text("\n".join(index), encoding="utf-8")


if __name__ == "__main__":
    main()
