# 야치요·나리타 · 지도 기반 숲과 실제 Blender 수목

[사쿠라시 수목](OSM-SAKURA-FOREST.ko.md)에서 사용한 지형 정합, OSM 제외 구역, 원형 메시 재사용, 선택 로딩을 야치요와 나리타에 적용했습니다. 기존 건물 및 GSI 지형 GLB와 별개로 전역 보기에서 선택 로드합니다.

| 야치요 북부 면형 숲 및 수목 | 나리타 남부 숲과 도로·수역 이격 |
| --- | --- |
| ![야치요 북부 숲 Cycles 렌더](renders/yachiyo-forest-close.jpg) | ![나리타 남부 숲 Cycles 렌더](renders/narita-forest-close.jpg) |
| [야치요 광역 렌더](renders/yachiyo-forest-oblique.jpg) | [나리타 광역 렌더](renders/narita-forest-oblique.jpg) |

## 범위와 검증 수치

2026-11-27 21:21:21 UTC [Geofabrik Kanto OSM 스냅샷](https://download.geofabrik.de/asia/japan/kanto.html)에 기록된 `natural=wood` 및 `landuse=forest` 다각형과 [국토수치정보 N03 2025](https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2025.html)의 야치요 12221·나리타 12211 경계를 사용했습니다. **© OpenStreetMap contributors · [ODbL 1.0](https://www.openstreetmap.org/copyright)**. 수목은 지도에 있는 실제 개별 나무나 실제 수종이 아닌, 지도에 기록된 숲 속의 시각적 대표 위치입니다. 기존 사쿠라를 포함해 세 도시의 이 작업 범위를 넘어 치바현 전체에 수목을 추가했다고 보지 않습니다.

| 원자료 및 표시 | 야치요 | 나리타 |
| --- | ---: | ---: |
| OSM 숲 다각형 / 합집합 | 149 / 3.76km² | 923 / 43.54km² |
| 대표 수목 / 구역 간격 | 1,485개 / 42m | 13,984개 / 49m |
| 이격으로 탈락한 후보 | 124 | 769 |
| 시야 선별용 1.6km 타일 | 26 | 98 |
| 실제 GPU 인스턴싱 / 개별 메시 예외 | 1,477 / 8 | 13,970 / 14 |
| 같은 모든 나무의 드로어블 (인스턴싱 전→후) | 1,485→67 | 13,984→289 |
| 나무 GLB (인스턴싱 전→후) | 355,164→108,544 B | 3,189,856→724,808 B |
| 나무 펼친 삼각형 (전후 동일) | 279,180 | 2,628,992 |
| 숲 바닥 삼각형 | 13,859 | 116,234 |
| 바닥 GLB (Meshopt 전→후) | 925,668→389,168 B | 7,507,252→3,198,524 B |

기존 각 도시의 GSI 140m 표집 DEM과 동일한 삼각형 보간으로 접지했습니다. 숲 바닥은 도로·철도·하천 중심선의 유형별 완충 폭, 건물 footprint, 물·습지 면을 빼고 원래 지형 각 삼각형에 맞춰 분할합니다. 6m 가장자리 가드를 사용하고 지형 겹침을 피하기 위해 숲 바닥에만 0.12m 오프셋을 뒀습니다. 도로 폭이나 GSI 표집 사이 국부 기복을 실측한 것이 아니며, 숲 바닥 기하가 기존 DEM 높이나 해안선을 고치지는 않습니다.

처음 진입에 숲 자산을 프리로드하지 않고, 해당 도시를 선택할 때 두 GLB(나무·바닥)를 불러옵니다. 총 추가 전송 파일 크기는 야치요 497,712 B, 나리타 3,923,332 B입니다. 각 수목 타일의 경계로 일반 프러스텀 선별이 가능하지만 멀리서 도시가 다 보이면 나리타에서 최대 289개 수목 드로어블에 약 263만 개 수목 삼각형이 여전히 존재합니다. 위 표는 동일 모델의 비교이지 모바일 실기기에서 보장하는 프레임이나 전체 메모리가 아닙니다.

실제 Chromium/SwiftShader에서 같은 도시 선택 후 확대 휠을 한 번 굴린 렌더 프레임을 비교했습니다. 390px의 전체 도시/확대 시점에서 야치요는 59→52, 나리타는 275→244 indexed instanced draw였고 1280px에서는 각각 59→50, 275→244였습니다. 이 측정은 나무 인스턴싱 호출만 세며 기존 건물·지형·숲 바닥의 일반 드로우 콜은 포함하지 않습니다. 최초 진입의 숲 요청은 0건, 도시마다 2건이었고 두 도시 사이를 오간 뒤 재방문 요청은 없었습니다. 로컬 렌더 시험은 이동통신 환경 또는 실제 모바일 프레임을 대신하지 않습니다.

## 소스와 다시 만들기

- 각 시의 `public/data/osm/{city}-forest-woodland.geojson.gz`와 `public/data/osm/{city}-forest-instances.json.gz`에 OSM ID 및 스냅샷/행정경계/GSI 소스 해시가 있습니다.
- 편집 원본 `blender/osm/{city}-forest.blend`에 세 수관 원형과 위치·바닥 메시가 포함됩니다. 가까운 렌더에는 해당 시 건물/지형 Blender 원본을 함께 불러와 Cycles 24샘플, 1400×900으로 출력했습니다.
- `test/forest-municipal.mjs`는 두 지역의 모든 뿌리 좌표와 GSI 보간, 데이터 해시, GPU 인스턴스 실제 위치, 3개 공유 메시, 바닥 GLB 삼각형 수를 검사합니다.

예를 들어, 야치요시 원본 반복 생성:

```sh
python tooling/prepare_osm_forest.py yachiyo.osm.pbf \
  blender/osm/yachiyo-city.json.gz blender/chiba-input.json \
  public/data/osm/yachiyo-forest-instances.json.gz public/data/osm/yachiyo-forest-woodland.geojson.gz \
  --municipality-code 12221 --spacing-m 42 \
  --upstream-sha256 7a098b5bab90b48552bd768b125971298eced83b9047bba6cdc6a0000d3b9542 \
  --upstream-timestamp 2026-11-27T21:21:21Z
blender -b -P tooling/build_osm_forest.py -- --name Yachiyo --render-prefix yachiyo-forest \
  --instances public/data/osm/yachiyo-forest-instances.json.gz \
  --output public/assets/osm/yachiyo-forest.glb --ground-output /tmp/yachiyo-forest-ground-unpacked.glb \
  --blend blender/osm/yachiyo-forest.blend --city-context blender/osm/yachiyo-city.blend \
  --render-dir docs/renders --camera -940 1730
gltfpack -i /tmp/yachiyo-forest-ground-unpacked.glb -o public/assets/osm/yachiyo-forest-ground.glb -kn -ke -c -noq
node test/forest-municipal.mjs
```

나리타는 시 경계 코드 12211, 간격 49m, 렌더 카메라 650 −3150을 사용했습니다.
