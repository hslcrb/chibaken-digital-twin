# 개발기 · Development log · 開発記録

[문서 내비게이터 / Documentation navigator / ドキュメント案内](../README.md)

| 기록 / Record / 記録 | 한국어 · English · 日本語 |
| --- | --- |
| 초기부터 운영 공개까지 7장 / Seven-chapter chronology / 初期から公開までの7章 | [한국어](DEVLOG.ko.md) · [English](DEVLOG.en.md) · [日本語](DEVLOG.ja.md) |
| 11.29 마감 보고 / Closeout / 締めくくり | [한국어](milestones/CLOSEOUT-20261129.ko.md) · [English](milestones/CLOSEOUT-20261129.en.md) · [日本語](milestones/CLOSEOUT-20261129.ja.md) |
| 11.29 운영 공개와 되돌리기 / Public viewer and rollback / 公開と切り戻し | [한국어](deployments/2026-11-29-public-viewer.ko.md) · [English](deployments/2026-11-29-public-viewer.en.md) · [日本語](deployments/2026-11-29-public-viewer.ja.md) |
| 병합 장부 / Merge ledger / マージ台帳 | [PR #1–#28](milestones/CLOSEOUT-20261129-LEDGER.md) |
| 기존 한국어 개발기 원문 / Korean source archive / 韓国語原文 | [Archive](../DEVLOG.ko.md) |
| 11.24 초기 Access 기록 / Historical Access rollout / 初期アクセス制限 | [한국어 원본](../2026-11-24-access-rollout.ko.md) |
| 초기 마일스톤 M0–M3 / Original project plan / 当初の計画 | [Roadmap](../ROADMAP.ko.md) |
| 언어판 범위·기준 SHA·해시 / Edition coverage and fingerprints / 言語別の範囲とハッシュ | [JSON](audits/devlog-coverage.json) |

## 주제별 이동 / Chapters / 章別案内

- 전역 · 좌표와 표고 / Prefecture · coordinates and elevation / 県全域・座標と標高: [한국어](DEVLOG.ko.md#terrain) · [English](DEVLOG.en.md#terrain) · [日本語](DEVLOG.ja.md#terrain)
- 철도·해양·피복과 정적 뷰어 / Rail, sea, land cover and the static viewer / 鉄道・海洋・土地被覆と静的ビューア: [한국어](DEVLOG.ko.md#viewer) · [English](DEVLOG.en.md#viewer) · [日本語](DEVLOG.ja.md#viewer)
- 연안과 치바 도심 · 축척을 나누다 / Coast and Chiba City · separating scales / 海岸と千葉市街・縮尺を分ける: [한국어](DEVLOG.ko.md#coast-city) · [English](DEVLOG.en.md#coast-city) · [日本語](DEVLOG.ja.md#coast-city)
- 11.28 · 사쿠라·후나바시 상세와 GPU 배치 / 11.28 · Sakura and Funabashi detail with GPU batching / 11月28日・佐倉・船橋の詳細とGPUバッチ: [한국어](DEVLOG.ko.md#sakura-funabashi) · [English](DEVLOG.en.md#sakura-funabashi) · [日本語](DEVLOG.ja.md#sakura-funabashi)
- 11.28 밤~11.29 새벽 · 다섯 도시와 숲 / 11.28 night–11.29 early morning · five cities and woodland / 11月28日夜〜29日未明・5市と森林: [한국어](DEVLOG.ko.md#regional) · [English](DEVLOG.en.md#regional) · [日本語](DEVLOG.ja.md#regional)
- 11.29 새벽 · 야토미 접합과 신카와 단구 / 11.29 early morning · Yatomi seam and Shinkawa terrace / 11月29日未明・弥富の接合と新川の段丘: [한국어](DEVLOG.ko.md#terrain-seams) · [English](DEVLOG.en.md#terrain-seams) · [日本語](DEVLOG.ja.md#terrain-seams)
- 11.29 오후 · 경주식 소스 버튼과 운영 공개 / 11.29 afternoon · source button and public viewer / 11月29日午後・ソースボタンと運用公開: [한국어](DEVLOG.ko.md#public-viewer) · [English](DEVLOG.en.md#public-viewer) · [日本語](DEVLOG.ja.md#public-viewer)

한·영·일 7장은 같은 사실을 다시 편집한 기록이다. 원문과 장면별 심화 자료 전체의 문장 단위 번역을 뜻하지 않는다.  
The seven chapters cover the same milestones across languages; the historical archive and detailed scene notes are not claimed to be fully translated.  
7章では各言語で同じ節目を扱う。旧原文や個別資料の全訳ではない。

## Integrated history / 통합 개발기 / 統合開発記録

[Single-source Korean, English, Japanese Markdown](INTEGRATED-HISTORY.md) · [Implementation log](INTEGRATED-HISTORY-IMPLEMENTATION.md). Build with `npm run build`; the generated reading page is `dist/history.html`. Existing historical editions remain intact.
