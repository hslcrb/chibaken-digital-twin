# 사쿠라 남부 야토미·가시마강 상류 — 골짜기 DEM 정밀화

사쿠라시 남부 사카도–야토미 일대 가운데 **동경 140.2268°, 북위 35.65555°** 중심의 1.8km 정사각형만 별도 상세 장면으로 제공합니다. 기존 사쿠라시 전역의 140m 표본과 다른 상세 지역을 덮지 않습니다. [사쿠라시 문화재 보존 활용 계획](https://www.city.sakura.lg.jp/material/files/group/61/Sakura_city_bunkazaichiikikeikaku202404.pdf)과 [시립 야토미 초등학교의 지역 소개](https://www.city.sakura.lg.jp/school/yatomi_es/12259.html)가 설명하는 가시마강 상류·지류 주변의 골짜기와 대지를 확인하기 위한 범위입니다.

![기존 140m DEM을 같은 위치에 샘플한 검수 장면](renders/sakura-yatomi-coarse.jpg)
![10m 간격으로 표본화한 GSI 상세 DEM, 고도 과장 없음](renders/sakura-yatomi-detail.jpg)
![가시마강 상류와 골짜기·대지 경계를 본 확대 렌더](renders/sakura-yatomi-kashima-close.jpg)

## 표고와 원본

- [국토지리원 표고 타일](https://maps.gsi.go.jp/development/demtile.html)(地理院タイル): DEM5A(z15)를 우선, 결측일 때 DEM10B(z14)를 사용했습니다. 가장자리·중심을 포함한 10m 간격 181 × 181 표본, **32,761점** 중 DEM5A 32,308점, DEM10B 453점입니다. 출처 URL 및 원본 PNG 12개의 SHA-256은 Blender 재현 입력의 `provenance.gsiTileSha256`에 있습니다. 이중 결측에는 인공 표고를 채우지 않고 생성이 중단됩니다. 구간 내 모델 표고는 4.88–37.73m였습니다. 10m는 이 메시에 다시 표본화한 간격이지 독립 실측 정확도가 아닙니다.
- 기존 시 전역의 140m DEM을 정확한 삼각형 보간으로 동일 32,761좌표에 대응시켰습니다. 절대 차이 평균 2.3817m, 95백분위 6.3256m, 2m 초과 15,840점입니다. 전체 최대 16.2587m, 가장자리 85m 제외 중심부 최대 14.8438m입니다. 이는 두 모델의 차이이지, 현장 높이에 대한 오차 실측은 아닙니다.
- 비교 렌더는 140m 메시에 해당하는 표고를 같은 10m 비교 격자로 재표본화한 진단 장면과 새 DEM의 대조입니다. 지형 과장 없이 같은 도로 윤곽과 동일 카메라·광원·팔레트·Cycles 32샘플로 렌더했습니다. 두 해상도가 만나는 웹 전환은 별도의 기존 지형 페더링을 사용합니다. 대규모 해안선이나 실측 수면을 새로 만들지는 않았습니다.

## 도로와 하천의 접지

[Geofabrik 관동 공개 PBF](https://download.geofabrik.de/asia/japan/kanto.html) 2026-11-27T21:21:21Z 스냅샷에서 사쿠라 트윈에 사용한 것과 동일한 추출을 사용했습니다. **© OpenStreetMap contributors**, [ODbL 1.0](https://www.openstreetmap.org/copyright); [건물 윤곽의 지역 부분집합](../public/data/osm/sakura-yatomi-footprints.geojson.gz)과 [선형 위치 부분집합](../public/data/osm/sakura-yatomi-lines.geojson.gz)을 별도로 제공합니다. GeoJSON의 건물 ID 9개, 평면 도로 105개 way 및 하천/개울 7개 way를 유지합니다. 층수로 높이를 추정한 건물이 2개, 유형의 기본값을 쓴 것이 7개입니다. OSM 미등록 시설을 추정해 넣지 않았습니다.

원본 중심선은 실제 위치에 배치하고 화면에서 읽히는 폭만 유형별로 근사했습니다. 동일 높이 레이어만 사용해 표기된 다리·터널·덮인 구간과 층위가 다른 OSM 선은 생략했습니다. 도로가 하천이나 건물 내부를 칠하지 않게 교차부를 정리하고, 프레임 경계로부터 85m 안쪽까지만 선형을 표시합니다. 하천 표시는 지면에서 0.035m 위, 도로는 0.075m 위이며, 지면을 절개한 평수위나 새 교량이 아닙니다. 도로 16,189 삼각형·하천선 1,912 삼각형은 각 GSI 지면 삼각형과 먼저 면 교차해 붙였습니다. 건물 아래 벽은 접지 보강 규칙을 사용합니다. 색은 표고 팔레트, 토지 피복이나 수목 센서스는 아닙니다.

## 재현과 검증

```sh
# 입력 PBF는 사쿠라시 건물 확장에서 쓴 N03 경계 주변 추출을 재사용합니다.
PYTHONPATH=tooling python tooling/prepare_sakura_yatomi.py \
  --footprints public/data/osm/sakura-city.geojson.gz \
  --city-dem blender/osm/sakura-city.json.gz --osm /path/to/sakura-region.osm.pbf
python tooling/yatomi_drape.py blender/osm/sakura-yatomi.json
blender -b --python-exit-code 1 -P tooling/build_osm_scene.py -- blender/osm/sakura-yatomi.json
gltfpack -i public/assets/osm/sakura-yatomi.glb -o /tmp/sakura-yatomi.glb -kn -ke -c -noq
```

원본 Blender 장면을 바탕으로 만든 GLB는 Meshopt 후 1,086,340B(전 2,580,484B)입니다. 83,196 삼각형과 6개 렌더 프리미티브가 유지되고 0면적 삼각형은 없습니다. Python 테스트는 실제 18,101 도로/하천 삼각형에서 모델 지면의 동일 평면 접지, 9개 건물과 겹침 배제, 원본 타일·OSM ID 일치 및 외곽을 확인합니다. 여기서 완료한 것은 작은 DEM 상세 구간이며 현 전체 측량·교량·고도 100% 일치 검증은 아닙니다.

Vite 프로덕션 빌드를 실행하고 로컬 Chromium WebGL을 390px 및 1280px 뷰포트에서 검사했습니다. 첫 화면은 상세 GLB를 요청하지 않았고, 야토미 선택에서 1회, 사쿠라 전역으로 나갔다 돌아올 때 추가 0회였습니다. 사쿠라 전역 보기도 그대로 열렸고 페이지 오류가 없었습니다. 물리 GPU 또는 운영 배포의 성능 수치는 아닙니다.

[후속 야토미 경계 보정과 같은 WebGL 시점](SAKURA-YATOMI-SEAM.ko.md). 본문의 1,086,340 B와 렌더는 최초 상세 장면을 기록한 값입니다. 최종 경계 보정 GLB는 1,059,036 B이며 원자료와 도로·수로·건물의 면은 동일합니다.
