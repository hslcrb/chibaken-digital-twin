# 사쿠라 도심 OSM 건물 · 첫 이관

도심 중심 140.2249°E, 35.7235°N 부근에 지도에서 얻은 건물 130개를 별도 상세 보기로 추가했습니다. 조사 영역은 EPSG:4326 기준 140.2208–140.2290°E, 35.7202–35.7268°N입니다. 표시된 건물은 해당 표본에서 얻은 OSM 객체이며 사쿠라시 건축물대장이나 시 전역 건물의 전수 목록이 아닙니다. OSM에 없는 건물은 추정 윤곽으로 채우지 않았습니다.

![사쿠라 도심의 OSM 건물 벽과 지붕, GSI 지형을 Blender Cycles로 본 조감](renders/sakura-center.jpg)

## 데이터와 범위

- [OSM API 원자료 요청](https://api.openstreetmap.org/api/0.6/map?bbox=140.2200,35.7194,140.2298,35.7276)에 처리 범위보다 약간 여유를 두었습니다. 면을 자르는 대신 대표점이 반열림 영역에 있는 객체에 소유권을 부여합니다. 세 객체는 소유 경계 밖이었고 포함된 130개는 이 표본에서는 모두 OSM way였습니다. 처리기는 multipolygon relation과 안쪽 구멍을 지원하지만 이 표본에 해당 relation은 없었습니다. [가공 건물 데이터](../public/data/osm/sakura-center.geojson)에 객체 ID, 건물 관련 태그, 원본 SHA-256을 남겼습니다. OSM API는 전체 현 다운로드에 반복 이용하지 않습니다.
- **© OpenStreetMap contributors**, [ODbL 1.0](https://www.openstreetmap.org/copyright). 원본 기여자명, 주소, 사진 등 건물 메시와 관계없는 데이터는 배포하지 않습니다. GeoJSON에 해당 데이터 라이선스를 명시했고, 프로젝트 코드 및 다른 데이터 출처의 라이선스와 구분합니다.
- 지면은 [GSI 표고 타일](https://maps.gsi.go.jp/development/demtile.html)에서 얻은 780m 범위의 10m 표본 6,241개입니다. 그중 DEM5A 6,161개, 원본 결측 위치의 DEM10B 대체 80개입니다. OSM 윤곽과 GSI 지형의 가공 기록 및 해시는 편집용 JSON에서 식별할 수 있습니다.
- 직접 높이 태그 0개, 층수 기반 근사 34개, 유형 기본값 96개입니다. 벽과 지붕은 실제 메시이나 평평한 지붕은 지도 윤곽에서 만든 기준 외형이며, 재질·입면·실측 높이·사용 상태를 나타내지 않습니다.

## Blender와 뷰어

링과 내부 구멍에 제약 삼각분할을 적용했습니다. 지면과 같은 대각선의 삼각형 위에서 벽 아래 높이를 계산하고 지표 아래로 0.35m를 연장해 뜨는 벽이 없도록 했습니다. 130m 구간 내의 서로 다른 발자국을 16개의 배치 메시로 묶었으며, 서로 다른 윤곽을 GPU 인스턴싱으로 뭉개지 않았습니다.

| 같은 메시 | Blender GLB | Meshopt, 양자화 없음 |
| --- | ---: | ---: |
| 파일 크기 | 1,080,220 B | 453,356 B |
| GLTFLoader 기준 메시 프리미티브 | 33 | 33 |
| 삼각형 | 14,185 | 14,185 |

기존 모델을 건드리지 않고 메뉴 또는 직접 주소에서만 새 구역을 선택합니다. 사쿠라성터 등 기존 상세 장면과 동시에 표시하지 않아 같은 위치에 서로 다른 건물이 겹치지 않습니다. 최초 내보내기 허용 검사에서는 다중 재질 메시가 GLTFLoader의 그룹으로 들어왔습니다. 그룹에서 발자국 수를 읽고 자식 프리미티브를 충돌 검사 대상으로 삼도록 바로잡았습니다. 이 결과와 CPU/GPU·모바일 실기기 FPS는 별개입니다.

### 재현

```sh
python -m pip install osmium==4.3.2 shapely==2.2.0 pillow==13.0.0
python tooling/extract_osm_buildings.py sakura-source.osm public/data/osm/sakura-center.geojson \
  --bbox 140.2208 35.7202 140.2290 35.7268 \
  --source-url 'https://api.openstreetmap.org/api/0.6/map?bbox=140.2200,35.7194,140.2298,35.7276'
python tooling/prepare_osm_scene.py public/data/osm/sakura-center.geojson blender/osm/sakura-center.json
CHIBA_OSM_RENDER=1 blender -b --python-exit-code 1 -P tooling/build_osm_scene.py
cp public/assets/osm/sakura-center.glb /tmp/sakura-center-plain.glb
npx --yes --package gltfpack@1.3.0 gltfpack -i /tmp/sakura-center-plain.glb \
  -o public/assets/osm/sakura-center.glb -kn -ke -c -noq
npm run verify && npm run build
```

[Blender 원본](../blender/osm/sakura-center.blend) · [압축 GLB](../public/assets/osm/sakura-center.glb) · [OSM 발자국](../public/data/osm/sakura-center.geojson). 같은 시점의 OSM 원본이 없으면 저장소의 파생 GeoJSON으로 메시를 재현합니다. 다음 범위는 시 경계 기준 추출, 1km 단위 타일 목록, 저메모리 배치 로딩과 기존 수작업 건물 대조입니다.

로컬 Chromium 390px·1280px에서 첫 화면 OSM 요청 0회, 링크로 선택 시 1회, 사쿠라성터로 이동한 뒤 브라우저 뒤로가기로 되돌아올 때 추가 0회를 재현했다. 설치된 기본 Chromium 실행 경로는 바이너리가 없어 동일 검사를 별도 로컬 Chromium으로 다시 실행했다.

### 원격 원본 재검증 · 표본 파일 출처 정정

깨끗한 원격 체크아웃에서 테스트하니 도심 데이터가 배치 처리 중 같은 위치의 간토 추출본으로 바뀌어, Blender 파생 입력에 기록한 API 파일 해시와 달랐다. 두 파일의 130개 ID는 같지만 취득 경로와 해시는 별개다. 원래 Blender에 넣었던 OSM API 파생 데이터만 복원해 SHA-256 일치를 확인했다. Blender 원본, 지면, 삼각형, GLB는 바꾸지 않았다. 이후 도심과 지역에서 받은 원본 파일과 출력 경로를 분리한다.
