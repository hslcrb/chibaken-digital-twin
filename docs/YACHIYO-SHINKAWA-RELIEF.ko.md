# 야치요 신카와 강변: 저지대와 단구 사이

야치요시의 신카와(新川)와 무라카미(村上)·가야다(萱田) 단구 경계를 해발 1.87~28.39m의 Blender 지형 메시로 보강했습니다. 중심 E140.1128° N35.7305°, 범위는 1.6×1.6 km입니다. [지바현 야치요 광역공원](https://www.pref.chiba.lg.jp/kouen/toshikouen/guidemap/yachiyo.html)은 기존 사면 녹지와 강변 공간을 설명하며, [야치요시 신카와 산책로](https://www.city.yachiyo.lg.jp/soshiki/46/4015.html)는 제방을 따라 산책로가 있음을 확인하는 현지 자료입니다. 운영 상황, 공사 및 통행 가능 여부를 표시하는 장면은 아닙니다.

![동일 Blender 카메라와 조명: 왼쪽 140m 시 전역 지형, 오른쪽 10m 상세](renders/yachiyo-shinkawa-compare.jpg)

## 데이터와 제작 방식

- [일본 국토지리원 DEM 타일](https://maps.gsi.go.jp/development/demtile.html): 10m 간격 161×161 격자, **25,921점** 중 DEM5A 24,561점·DEM10B 1,360점. 선택에 실제 사용한 PNG 11개의 해시와 파일 경로는 공개 Blender 재현 입력에 기록했습니다. 수치가 없는 지점에 임의 표고를 넣지 않았습니다.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. 공개 야치요시 건물 자료와 같은 `2026-11-27T21:21:21Z` Geofabrik Kanto 원본에서 만든 시용 PBF (SHA-256 `6aaa2d716b9ba8b0670e69adaf3b719e6f32a08c75ddf6896b7c41a7912afa25`)를 사용했습니다. 별도 공개 자료에 **건물 185개, 지상 도로·보행·자전거로 382개, 하천 2개**의 OSM ID를 보존했습니다. 건물 높이는 3개 미터 표기, 5개 층수 환산, 177개 기본 추정입니다.
- 지상 선형은 실제 DEM 삼각형마다 잘라 28,061면의 도로·보행 리본과 1,081면의 하천 중심선 리본으로 만들었습니다. OSM 건물 안쪽 및 물길과 지상 도로의 겹침은 잘랐습니다. 신카와의 모델 선은 [OSM 60618348](https://www.openstreetmap.org/way/60618348)이며, 실제 강폭·제방 단면과 수심을 나타내지 않습니다. 교량·터널·비지상 층은 근거 없이 모델링하지 않았습니다.
- 140m 야치요시 전역 모델을 동일 10m 좌표에 재표본화했을 때 상세 모델과 **평균 절대 차이 1.8557m**, **95백분위수 6.1458m**, **최대 13.3498m**, 2m 초과 8,035점이었습니다. 외곽을 제외해도 최대 차이는 13.3498m입니다. 이 차이는 현장 오차가 아니라 두 모델 사이의 차이입니다. 비교 이미지는 동일 카메라·조명·색상 범위·외곽 접합을 사용했습니다.
- 야토미에서 검증한 물리적인 경계 접합을 재사용했습니다. 개관용 GLB를 1×로 정규화해 읽어, 가장자리 안쪽 50m까지 개관 지형 높이와 맞춘 뒤 75m부터 원본 고도로 완전히 돌아옵니다. 외곽 표고점 4,896개만 표시용으로 변경했습니다. 도로·수로·건물 지지 격자는 그대로입니다. 디더가 가장 많이 겹치는 1,812개 정점의 평균 표고 차이는 3.3204m에서 0.0001m 미만, 최대는 11.8927m에서 0.0007m로 줄었습니다. 정점 사이 14,512점도 비교해 평균 0.0009m, 최대 0.3355m를 얻었습니다.

![같은 상세 장면의 신카와 강변 Blender 렌더](renders/yachiyo-shinkawa-close.jpg)

## 검사와 재현

- Blender 원본 2,077,192B, Meshopt GLB **1,301,208B**, 프리미티브 33개·삼각형 85,731개·면적 0인 면 0개. 개관 연결 전후에 지면 외 32개 메시의 기하와 185개 건물 ID가 일치합니다.
- 모든 29,142개 도로·수로 삼각형에서 DEM 평면 접지와 건물과 겹치지 않음을 검사했습니다. 원본 25,921개 GSI 표고는 따로 유지합니다.
- Chromium 390px/1280px에서 기본 접속 시 상세 GLB 요청 0회, 링크 선택 시 1회, 개별 상세를 나갔다 뒤로 돌아오면 추가 0회. 야치요시 전역 경로도 정상입니다.

```sh
python tooling/prepare_sakura_yatomi.py --profile yachiyo-shinkawa \
  --footprints public/data/osm/yachiyo-city.geojson.gz \
  --city-dem blender/osm/yachiyo-city.json.gz --osm /path/to/yachiyo.osm.pbf \
  --output /tmp/yachiyo-capture.json \
  --osm-output public/data/osm/yachiyo-shinkawa-footprints.geojson.gz \
  --line-output public/data/osm/yachiyo-shinkawa-lines.geojson.gz
python tooling/yatomi_drape.py /tmp/yachiyo-capture.json
gzip -n -9 -c /tmp/yachiyo-capture.json > /tmp/yachiyo-capture.json.gz
THREE_ROOT=node_modules/three node tooling/audit-yatomi-seam.mjs \
  public/assets/chiba-prefecture.glb /tmp/yachiyo-capture.json.gz /tmp/yachiyo-audit.json
python tooling/bake-yatomi-seam.py \
  /tmp/yachiyo-capture.json.gz /tmp/yachiyo-audit.json /tmp/yachiyo-shinkawa.json
CHIBA_OSM_OUTPUT=/tmp blender -b --python-exit-code 1 -P tooling/build_osm_scene.py -- /tmp/yachiyo-shinkawa.json
gltfpack -i /tmp/yachiyo-shinkawa.glb -o public/assets/osm/yachiyo-shinkawa.glb -kn -ke -c -noq
blender -b /tmp/yachiyo-shinkawa.blend --python-exit-code 1 \
  -P tooling/render_yachiyo_shinkawa.py -- detail docs/renders
```
