# 사쿠라시 전역 · OSM 건물 7,004개를 Blender 메시로

사쿠라시 [OSM 자료 스냅샷](SAKURA-OSM-DATA.ko.md)에 포함된 7,004개 건물에 각각 벽과 지붕 면을 만들었습니다. 행정경계 안에 대표점이 있는 건물만 쓰고, OSM에 없는 건물은 채워 넣지 않았습니다. 도심 130개 표본과 다른 뷰이므로 둘의 수를 합산하지 않습니다. 사쿠라성터·무가 저택·호타 저택과 정원의 기존 상세 모델도 유지합니다.

| 사쿠라시 전역 | 서쪽 주거지 확대 |
| --- | --- |
| ![사쿠라시 OSM 건물 분포와 지표의 Blender 조감](renders/sakura-city.jpg) | ![서쪽 주거지 OSM 건물 메시의 Blender 조감](renders/sakura-city-west.jpg) |

## 실제 데이터와 근사 구분

- 2026-11-27 21:21:21 UTC 간토 OSM 스냅샷의 way 6,989개와 multipolygon relation 15개를 사용했습니다. GeoJSON부터 Blender 작성용 입력과 웹 메시 그룹까지 총계가 일치합니다.
- 16.8×16.8km 범위의 GSI DEM10B에서 140m 간격의 **14,641개** 지면 위치를 사용했습니다. 90개 원본 타일 해시, GSI 지형과 OSM 원본 해시는 [가공 입력](../blender/osm/sakura-city.json.gz)에서 확인할 수 있습니다. 출력 범위를 시계와 동일하게 자르는 대신 사쿠라시 외부가 이어지는 지면 여유를 두었습니다.
- 정확한 높이 태그를 쓸 수 있는 건물은 0개였고, 층수로 근사한 339개와 유형 기본값을 쓴 6,665개입니다. 건물 평면은 OSM 기반이지만 입면·지붕·층고는 실측 복원이 아닙니다. 조감용 지면의 세부 접지는 [도심 10m 표본](SAKURA-OSM-BUILDINGS.ko.md)과 동일 정밀도가 아닙니다.

## 메시, 압축과 접지

1. 원본의 대표 좌표를 1.4km 공간 구간에 배정했습니다. 서로 다른 윤곽을 합쳐 같은 모양으로 복제하지 않았습니다.
2. 내부 중정 링을 건너뛰는 제약 삼각분할로 지붕을 닫고, 위치마다 지면 삼각형과 같은 평면식으로 벽 하단을 맞췄습니다. 46개 건물 배치와 지면 하나를 Blender 원본에서 다시 열었습니다.
3. 정밀도를 줄인 16비트 GLB 시험(보정 전 1,321,944 B)은 동일 삼각형 수만 보고 통과시키지 않았습니다. 디코딩한 면을 검사하니 9개가 면적을 잃었습니다. 위치를 양자화하지 않는 Meshopt를 선택했습니다.

| 같은 Blender 출력 | 접지 보정 후 기본 내보내기 | 접지 보정 후 Meshopt |
| --- | ---: | ---: |
| GLB | 7,806,764 B | 2,780,692 B |
| GLTFLoader 원시 메시 | 102 | 102 |
| 삼각형 | 148,035 | 148,035 |
| 면적 0인 삼각형 | 0 | 0 |

## 기존 지도와의 연결

일반 아틀라스 진입에서는 두 OSM GLB를 내려받지 않습니다. 전역 뷰와 도심 표본은 이름을 눌렀을 때만 한 번 요청합니다. 사쿠라성터·도심·전역은 배타적으로 전환되며 되돌아왔을 때 캐시된 원본을 다시 씁니다. 390px·1280px 로컬 Chromium에서 처음 0회, 전역 1회, 도심 1회, 성터를 거쳐 뒤로 가도 두 파일에 추가 요청 0회를 확인했습니다. 기존 관리 코드는 자동으로 좁은 랜드마크를 고르게 두었고 전역 뷰만 낮은 시작 줌을 허용했습니다. 시 전역 충돌 그리드 간격은 지면 표본과 같은 140m로 두고 실제 메시는 사용합니다. 실기기 프레임·웹GL 메모리 사용량·운영 배포는 이 시험에서 확인한 항목이 아닙니다.

검증: Node 37, Python 18, TypeScript 검사와 Vite 프로덕션 빌드. GitHub에 올릴 도심 표본과 간토 원본으로 다시 받은 도심 추출은 버전이 다름을 입력 해시로 감지해, 첫 도심 장면의 승인된 자료를 그대로 유지했습니다.

## 다시 만들기

원본 건물 라이선스와 분리 방식은 [데이터 문서](SAKURA-OSM-DATA.ko.md)를 참조합니다. 저장소의 파생 입력을 쓰면 새 다운로드 없이 동일 입력으로 Blender 파일을 생성할 수 있습니다.

```sh
gzip -dc blender/osm/sakura-city.json.gz > /tmp/sakura-city.json
CHIBA_OSM_RENDER=1 blender -b --python-exit-code 1 -P tooling/build_osm_scene.py -- /tmp/sakura-city.json
cp public/assets/osm/sakura-city.glb /tmp/sakura-city-plain.glb
npx --yes --package gltfpack@1.3.0 gltfpack -i /tmp/sakura-city-plain.glb \
  -o public/assets/osm/sakura-city.glb -kn -ke -c -noq
```

[편집용 Blender 원본](../blender/osm/sakura-city.blend) · [웹 GLB](../public/assets/osm/sakura-city.glb) · [독립 ODbL GeoJSON](../public/data/osm/sakura-city.geojson.gz).
