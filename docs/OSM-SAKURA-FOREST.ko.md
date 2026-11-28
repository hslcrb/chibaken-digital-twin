# 사쿠라시 전역 · 지도에 기록된 숲과 Blender 수목

[사쿠라시 전역 보기](https://twin.chibaken.rhee.life/?view=sakura-osm-city)에서 이미 있던 건물과 같은 국토지리원 지면 위에 숲을 얹었습니다. 경주 디지털 트윈의 [수목 이격 검사](https://github.com/hslcrb/gyeongju-digital-twin/blob/23f623558a166033759910ed5c29ef67783d71f0/src/forest-clearance.ts)와 [나무 GPU 배치](https://github.com/hslcrb/gyeongju-digital-twin/blob/23f623558a166033759910ed5c29ef67783d71f0/src/forest-instance-batches.ts)의 접근을 참고했습니다. 경주 데이터나 모델을 복제하지 않고 치바의 원자료와 좌표계에 맞춰 새로 만들었습니다.

| 전역 중 남부 숲 윤곽 | 숲 가까이 보기: 줄기·가지·수관과 비워 둔 길 |
| --- | --- |
| ![사쿠라시 남부 숲과 이격 구역 Cycles 렌더](renders/sakura-forest-oblique.jpg) | ![사쿠라시 남부 가까운 수목과 숲 바닥 Cycles 렌더](renders/sakura-forest-close.jpg) |

## 출처와 수량

- Geofabrik Kanto의 2026-11-27T21:21:21Z [OSM 추출본](https://download.geofabrik.de/asia/japan/kanto.html)에서 `natural=wood` 또는 `landuse=forest`를 선택했습니다. 지도에 없는 숲·수종·나무 위치의 실측을 주장하지 않습니다. OSM 저작자와 데이터 라이선스는 **© OpenStreetMap contributors / ODbL 1.0**이며 [라이선스 원문](https://www.openstreetmap.org/copyright)과 OSM ID를 데이터에 기록했습니다.
- [국토수치정보 N03 2025](https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2025.html)의 사쿠라시 경계 안에서 469개 숲 다각형의 약 20.10km²를 사용했습니다. 도로·철도·하천 중심선 7,535개에 종류별 완충 폭을 두고 건물 바닥(7,004개), 수면·습지 면(30개)을 빼서 약 19.58km²의 숲 바닥을 남겼습니다. 폭은 지도에 적힌 실측 도로 폭이 아닙니다.
- 숲 영역 내 42m 셀마다 같은 좌표에서 반복 가능한 난수로 대표 나무를 배치했습니다. 경계와 제외 마스크에 6m 미만으로 접근하지 않게 했고, 521개 후보 위치를 제외한 **8,805개**를 남겼습니다. 원본에는 해당 영역 수종 표기가 없어 세 수관 형태(넓은 수관/침엽형/혼합형)는 조형 변형이며 실제 수종 추정이 아닙니다.
- [기존 사쿠라시 Blender 지형](../blender/osm/sakura-city.json.gz)의 GSI DEM 삼각형과 동일한 대각선·보간식을 사용했습니다. 배치와 숲 바닥은 같은 평면에서 생성했고 바닥만 0.12m 들어 올려 겹치는 깊이 버퍼를 피했습니다. 지형 가장자리 450m 전환 구간에는 배치하지 않습니다. **이 작업은 140m 표집의 사쿠라시 전역 표고를 더 촘촘하게 만드는 작업이 아니며, 나무의 개체별 실측 또는 치바현의 모든 지형 검증이 아닙니다.**

## 제작과 표시 비용

실제 줄기·가지·수관을 가지는 3개 Blender 원형 메시를 연결 복제했습니다. 1.6km 공간 타일 60개, 전체 176개 수목 드로어블로 묶어 카메라 시야 밖 타일을 통계적으로 제외할 수 있습니다. Blender의 GPU 내보내기는 한 타일에 하나만 있는 종류를 일반 메시로 남겼습니다. 숲 바닥은 수목과 다른 단면 63개, 삼각형 50,911개입니다.

| 같은 사쿠라시 수목의 glTF 내보내기 | 인스턴싱 끔 | 타일별 GPU 인스턴싱 |
| --- | ---: | ---: |
| 수목 파일 크기 | 2,011,196 B | 459,272 B |
| 전체 수목 드로어블(모두 보이는 최악 기준) | 8,805 | 176 |
| 검증한 개체 수 / 원형 메시 수 | 8,805 / 3 | 8,805 / 3 |
| 펼친 수목 삼각형 수 | 1,655,340 | 1,655,340 |

지도에서 사쿠라시 전역을 선택하면 트리와 바닥 GLB가 각각 한 번만 선택 로드됩니다. 다른 장면으로 전환하면 동일한 캐시 그룹과 함께 숨고, 기존 그룹이 캐시에 남아 있으면 돌아와도 다시 요청하지 않습니다. 390px/1280px Chromium SwiftShader로 첫 화면 0건, 선택 2건, 성터 갔다가 재방문 0건을 확인했고, indexed instanced WebGL 호출을 직접 확인했습니다. 건물·지형과 함께 도는 최저 모바일 프레임을 보증하지 않으며, 비교의 176은 브라우저 전체 프레임의 드로우 콜 수가 아닙니다. 수목+바닥 GLB 1,913,308 B는 전송 파일 크기입니다. 구문 분석 이후 geometry 버퍼 2,730,570 B와 인스턴스 행렬 563,008 B는 확인된 배열 크기 합계일 뿐 브라우저 전체 메모리나 GPU 메모리를 뜻하지 않습니다.

Meshopt를 바닥만 적용한 이유가 있습니다. 나무와 바닥을 합친 gltfpack 시험은 도시 전역에 걸친 3개 인스턴스 메시로 다시 합쳐 시야 밖 타일 선별이 무너졌습니다. 원래 수목 GLB를 그대로 두고 바닥만 float Meshopt로 줄였습니다(3,349,904→1,454,036 B).

## 확인·재현

- [OSM 숲 다각형(ODbL)](../public/data/osm/sakura-forest-woodland.geojson.gz), [대표 위치·바닥 삼각형·원본 해시(ODbL)](../public/data/osm/sakura-forest-instances.json.gz)
- [편집 가능한 Blender 원본](../blender/osm/sakura-forest.blend), [배치 인스턴싱 GLB](../public/assets/osm/sakura-forest.glb), [숲 바닥 GLB](../public/assets/osm/sakura-forest-ground.glb)
- `test/forest-four-way.mjs`는 모든 뿌리 및 바닥의 GSI 보간 오차, OSM 키, 타일, GLB 개체 수 및 좌표·방향을 확인합니다. `test/forest-mask.py`는 OSM 원자료를 다시 읽어 8,805개 뿌리의 6m 이격 및 숲 다각형 내부를 검사합니다.

```sh
# chiba-osm 이전 사쿠라시 전역 작업과 같은 Kanto snapshot / 사쿠라 지역 추출본 사용
python tooling/prepare_sakura_forest.py sakura-region.osm.pbf \
  blender/osm/sakura-city.json.gz blender/chiba-input.json \
  public/data/osm/sakura-forest-instances.json.gz public/data/osm/sakura-forest-woodland.geojson.gz \
  --upstream-sha256 7a098b5bab90b48552bd768b125971298eced83b9047bba6cdc6a0000d3b9542 \
  --upstream-timestamp 2026-11-27T21:21:21Z
blender -b -P tooling/build_sakura_forest.py -- \
  --ground-output /tmp/sakura-forest-ground-unpacked.glb \
  --city-context blender/osm/sakura-city.blend --render-dir docs/renders
gltfpack -i /tmp/sakura-forest-ground-unpacked.glb \
  -o public/assets/osm/sakura-forest-ground.glb -kn -ke -c -noq
node test/forest-four-way.mjs
```
