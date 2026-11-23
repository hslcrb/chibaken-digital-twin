# 치바현 지표 피복: 숲·농경지·시가지

기존에는 표고만으로 땅 색을 골랐다. 도쿄만 매립지와 보소 구릉처럼 고도가 비슷해도 쓰임이 다른 곳이 모두 같은 녹색으로 읽혔다. 이번 작업은 위성 기반 ESA WorldCover 분류를 Blender 지형 표면 색에 반영한다. 실사 항공사진을 덮는 방식이 아니라 **지역마다 실제로 분류된 지표를 바탕으로 한 색 표현**이다.

![지표 피복 분류를 입힌 치바현 Blender 렌더](renders/chiba-landcover.jpg)

## 출처 및 재현

[ESA WorldCover 10m 2021 v200](https://esa-worldcover.org/en/data-access), [Zanaga 외(2022)](https://doi.org/10.5281/zenodo.7254221), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium

1. 두 원본 GeoTIFF의 다운로드 경로와 SHA-256을 [출처 파일](land-cover-sources.json)에서 확인한다.
2. GDAL로 타일을 먼저 모자이크하고, 지형의 260×310 셀 중심과 정확히 일치하는 격자로 최빈 분류를 구한다. 단순 평균 보간을 쓰면 예를 들어 숲(10)과 시가지(50)가 초지(30)로 바뀌는 오류가 생긴다. 색상의 시각 보간은 이 지리 데이터 처리 이후에만 일어난다.
3. 지표가 존재하는 20,620개 지점에만 적용한다. ESA 2021과 N03 2025 경계 사이에서 나타나는 현황 차이는 최신도 오류·실제 변화·해안 소구역의 분류 차이일 수 있어, 영구 수면 분류도 보존한다.
4. Blender에서 분류 색과 기존 표고 색을 77:23으로 섞어 색상 속성으로 기록하고 GLB에 포함한다. 큰 이미지, 새로운 런타임 요청, 셰이더 실행에 필요한 외부 서비스는 추가하지 않는다.

```mermaid
flowchart LR
  A["위성 기반 분류<br/>WorldCover 2021"] --> B["GDAL<br/>모자이크 + 최빈값"]
  C["기존 GSI 지형과 N03 경계"] --> B
  B --> D["Blender<br/>정점 색상"]
  D --> E["같은 3D 화면에 GLB 배포"]
```

| 우세 지표 분류 | 지형 샘플 |
| --- | ---: |
| 산림 | 11,380 |
| 초지 | 372 |
| 농경지 | 4,142 |
| 시가지 | 4,352 |
| 나지 및 희박한 식생 | 19 |
| 영구 수면 | 348 |
| 초본 습지 | 7 |

표는 모형 격자의 분류 수량으로, 행정통계나 면적 측정치가 아니다. 시가지 분류가 있어도 개별 건물, 도로 폭, 건축연대 또는 잔디의 정확한 색까지 알아낸 것은 아니다. 해변·갯벌을 이 해상도로 공인 경계처럼 해석하지 않는다.

```sh
python tooling/prepare_landcover.py blender/chiba-input.json N33E138.tif N36E138.tif blender/chiba-landcover.json
blender -b --python tooling/build_blender.py
blender -b blender/chiba-prefecture.blend --python tooling/build_marine.py
blender -b blender/chiba-prefecture.blend --python tooling/render_landcover.py -- "$PWD/docs/renders/chiba-landcover.jpg"
npm run verify
```

현재 지형의 위치·노멀·인덱스는 변경 전 GLB와 각각 같은 해시를 확인했다. 이전 버전 GLB와 다시 비교할 때는 `THREE_ROOT="$PWD/node_modules/three" node tooling/compare_terrain.mjs before.glb public/assets/chiba-prefecture.glb`를 사용한다. 지표 텍스처의 색만 변경하므로 철도 레이어와 시정촌 포커스는 기존 구조를 그대로 사용한다.
