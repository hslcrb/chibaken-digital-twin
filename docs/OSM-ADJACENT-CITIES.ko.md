# 사쿠라 인접 지역 · 인자이와 요쓰카이도 OSM 건물

사쿠라·야치요·나리타의 옆에 **인자이시 1,415개, 요쓰카이도시 5,903개** 건물 메시를 추가했다. 동일한 기준과 스냅샷의 다섯 시에 48,919개이며, 검사에서 시 간 중복 ID 0개다. 사쿠라 도심 시험의 130개와 수작업 장면은 더하지 않는다. 인자이의 수량이 작다고 실제 집의 수가 적다고 해석하지 않는다.

| 인자이 | 요쓰카이도 |
| --- | --- |
| ![인자이 지형과 OSM 건물을 Blender Cycles로 렌더](renders/inzai-city.jpg) | ![요쓰카이도 지형과 OSM 건물을 Blender Cycles로 렌더](renders/yotsukaido-city.jpg) |

## OSM과 표고

[같은 Geofabrik 간토 스냅샷](SAKURA-OSM-DATA.ko.md), OSM 기여자 ©와 ODbL 1.0. N03 인자이 12231·요쓰카이도 12228을 이용해 대표점으로 판정한다. 각 시의 데이터에는 원본 해시를 넣었다. 지형은 국토지리원 DEM10B를 140m마다 표본화한 광역용 모델이다. 개별 건물의 m 높이 태그 또는 층수를 적용하고, 나머지에는 용도별 기본값을 사용했다.

| 측정·검사 | 인자이 | 요쓰카이도 |
| --- | ---: | ---: |
| 건물 OSM ID / relation | 1,415 / 7 | 5,903 / 2 |
| m 높이 / 층수 근사 / 기본값 | 3 / 111 / 1,301 | 1 / 189 / 5,713 |
| GSI 표본 / 타일 | 14,641 / 81 | 5,041 / 30 |
| GLB Blender 기본 → Meshopt float | 2,385,496 → 926,784 B | 6,114,228 → 2,173,208 B |
| 삼각형 전후 동일 / 퇴화 | 58,434 / 0 | 108,173 / 0 |
| 교정 전 모델 지면 최대 간극 | 2.701m | 2.029m |
| 교정 후 모델 지면과 벽 하단 보간 오차 | 3cm 미만 | 3cm 미만 |

[접지 보정](OSM-TERRAIN-CONTACT.ko.md)을 그대로 적용했다. 이 표에서 3cm는 비교한 모델 격자 내의 오차이며 실제 건물 기초나 실측 지면의 오차가 아니다. 새 뷰는 각 시의 중심·OSM 개수·초기 범위를 공유 장소 목록에 한 번 정의한다. 첫 접속에서 먼저 내려받는 대신 사용자 선택 시만 지형과 건물을 함께 로드한다.

- 인자이 [데이터](../public/data/osm/inzai-city.geojson.gz) · [Blender 원본](../blender/osm/inzai-city.blend) · [GLB](../public/assets/osm/inzai-city.glb)
- 요쓰카이도 [데이터](../public/data/osm/yotsukaido-city.geojson.gz) · [Blender 원본](../blender/osm/yotsukaido-city.blend) · [GLB](../public/assets/osm/yotsukaido-city.glb)
- [Blender·압축 재현](SAKURA-OSM-CITY.ko.md#다시-만들기). 인자이 중심 140.176301887 / 35.795325365, half 8400 m. 요쓰카이도 중심 140.175714877 / 35.66639664, half 4900 m. 둘 다 step 140 m·chunk 1400 m·regional-dem.
