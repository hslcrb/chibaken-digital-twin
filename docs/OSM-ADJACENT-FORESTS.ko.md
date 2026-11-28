# 인자이·요쓰카이도 · OSM 숲과 Blender 수목

[사쿠라](OSM-SAKURA-FOREST.ko.md)와 [야치요·나리타](OSM-MUNICIPAL-FORESTS.ko.md)에 이어 인자이시·요쓰카이도시의 지도상 숲을 같은 파이프라인으로 제작했습니다. 각 도시의 기존 GSI 표고와 건물 외곽은 변경하지 않았습니다.

| 인자이 | 요쓰카이도 |
| --- | --- |
| ![인자이 숲과 지도에 기록된 길, 사선 근경](renders/inzai-forest-close.jpg) | ![요쓰카이도 숲 사선 근경](renders/yotsukaido-forest-close.jpg) |
| [광역 렌더](renders/inzai-forest-oblique.jpg) | [광역 렌더](renders/yotsukaido-forest-oblique.jpg) |

[Geofabrik Kanto](https://download.geofabrik.de/asia/japan/kanto.html) 2026-11-27 21:21:21 UTC OSM 스냅샷(© OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright))의 `natural=wood`, `landuse=forest`를 [일본 국토수치정보 N03 2025](https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2025.html) 시 경계(인자이 12231, 요쓰카이도 12228)에 잘라 사용했습니다. 뿌리는 실제 개별 수목 좌표나 수종 조사가 아닌 **지도에 기록된 숲의 대표 위치**입니다.

| 검증 항목 | 인자이 | 요쓰카이도 |
| --- | ---: | ---: |
| OSM 숲 다각형 / 합집합 면적 | 337 / 20.492 km² | 135 / 5.102 km² |
| 대표 수목 / 샘플 간격 | 6,656 / 49 m | 2,254 / 42 m |
| 제외된 이격 후보 | 431 | 161 |
| 시야 선별용 1.6 km 타일 | 46 | 21 |
| GPU 인스턴스 / 개별 메시 예외 | 6,651 / 5 | 2,253 / 1 |
| 같은 수목 드로어블: 개별 → 인스턴싱 | 6,656 → 136 | 2,254 → 57 |
| 수목 삼각형: 전후 동일 | 1,251,328 | 423,752 |
| 수목 GLB: 개별 → 인스턴싱 | 1,527,068 → 353,012 B | 529,808 → 136,164 B |
| 숲 바닥 삼각형 | 48,322 | 12,508 |
| 바닥 GLB: 비압축 → Meshopt | 3,189,000 → 1,398,024 B | 813,136 → 352,280 B |
| 선택 시 총 숲 자산 | 1,751,036 B | 488,444 B |

숲 바닥을 OSM 물·습지, 도로·철도·하천 완충 폭, 렌더되는 건물 footprint에서 차감한 뒤 기존 140m GSI 표고 메시의 SW–NE 삼각형에 맞췄습니다. 모든 수목 뿌리는 해당 숲과 마스크 가장자리에서 6 m 이상 이격됩니다. 이 높이와 이격은 모델 기준이며 해상도보다 작은 기복이나 실제 폭을 실측한 것은 아닙니다. 의도적으로 성긴 대표 수목을 배치한 작업이며, 개별 수관으로 꽉 찬 실사 밀도나 측량 수준의 지형 정확도를 뜻하지 않습니다.

`test/forest-adjacent.mjs`는 압축 원자료와 시 DEM 해시, 전체 뿌리 및 바닥 삼각형의 높이, 실제 GLB 인스턴스 변환과 3종 공유 메시를 검사합니다. `test/forest-adjacent-mask.py`는 모든 뿌리의 원본 OSM 숲 포함 여부와 6 m 이격을 검증합니다. 각 도시에서 처음 선택할 때 수목·바닥을 별도 다운로드하며, 시야 밖 타일은 Three.js 프러스텀 선별을 받습니다. 멀리서 도시 전체가 화면에 들어오면 수목 삼각형이 대부분 그려질 수 있습니다. 표의 바이트는 전송 파일 크기이며 압축 해제 후 메모리나 모바일 실기기 FPS와 같지 않습니다.

Chromium/SwiftShader의 390px·1280px 렌더에서 도시 보기 → 휠 확대 후 인스턴싱 호출이 인자이 130→103회, 요쓰카이도 56→49회로 줄었습니다. 처음 진입할 때 숲 요청은 없었고, 선택마다 두 파일 요청, 재방문에는 추가 요청이 없었습니다. 이 호출 수는 숲 수목의 indexed instanced draw이며 건물·지형 또는 일반 수목 예외의 draw, FPS나 전체 GPU 메모리 사용량이 아닙니다.

편집 원본은 `blender/osm/{city}-forest.blend`, 원본 해시 및 OSM ID는 `public/data/osm/{city}-forest-{instances.json,woodland.geojson}.gz`에 있으며 렌더는 기존 시 지형과 숲을 함께 놓아 Cycles 24샘플로 1,400×900 출력했습니다. [야치요·나리타의 생성 예](OSM-MUNICIPAL-FORESTS.ko.md#소스와-다시-만들기)와 동일한 도구에 인자이 `12231 / 49 / (1415, 1804)`, 요쓰카이도 `12228 / 42 / (1391, 3813)`을 각각 경계 코드, 샘플 간격, 근경 중심 좌표로 넣으면 재생성할 수 있습니다.
