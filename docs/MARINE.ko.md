# 02 · 치바의 해수면과 도쿄만·태평양을 따로 읽기

1차 모델에서는 치바현 외곽이 잘 보였지만, 도쿄만 반대쪽 땅도 수심도 없어서 바다가 전부 한 평면처럼 보였다. 이번에는 **후쓰곶 너머 우라가 수로, 얕은 도쿄만 안쪽, 구주쿠리 앞바다 선반, 보소 남동쪽 깊은 물**을 좌표가 고정된 두 가지 표현으로 나눴다. 해수면 모드에는 색 구배와 작은 물결을, 해저 지형 모드에는 격자의 실제 수치에서 가공한 표면을 쓴다.

## 출처, 표본 및 수직 기준

- 수심 원자료: NOAA National Centers for Environmental Information. 2022. *ETOPO 2022 15 Arc-Second Global Relief Model*. [DOI와 메타데이터](https://doi.org/10.25921/fd45-gt74), [GeoTIFF 디렉터리](https://www.ngdc.noaa.gov/mgg/global/relief/ETOPO2022/data/15s/15s_surface_elev_gtif/). 15초각, WGS84·EGM2008 기준이며 수로용 정밀해도나 관측 원자료가 아닌 편집·융합 격자다.
- 물·육지 분리: [국토교통성 국토수치정보 N03 2025](https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2025.html)의 이바라키·치바·도쿄·가나가와 네 행정 폴리곤을 지형 창에 래스터화했다. 소속이 다른 땅을 치바현에 편입하지 않는다. 행정 도형이 조간대의 조위별 노출을 뜻하지도 않는다.
- 참고: [치바현 해안 유지관리](https://www.pref.chiba.lg.jp/kendosei/kendo/documents/03kaigan-2025.pdf), [환경성 산반제·야쓰 해역](https://www.env.go.jp/en/nature/biodic/kaiyo-hozen/kaiiki/engan/12207.html), [치바현 자연공원](https://www.pref.chiba.lg.jp/shizen/kouen/shizenkouen/chiba.html), [후나바시 산반제](https://www.city.funabashi.lg.jp/funabashistyle/en/003/p042829.html), [다테야마만](https://maruchiba.jp/spot/detail_10584.html). 링크는 지역 식별용으로 쓰고 사진을 복제하지 않았다.
- 원본 15초각 격자의 셀은 이 위도에 대략 동서 0.38×남북 0.46km다. 정적 배포 장면은 139.36–141.31°E, 34.57–36.22°N 창에 230×224점(대략 0.77×0.82km)으로 뽑았다. 치바현 GSI 지표의 색상과 지형 기본 파일은 그대로 유지했다. 해저는 가로 km 좌표에 세로를 2.5배, 치바 육상은 기존대로 9배로 표시한다.

가공 후에는 바다 32,104점과 주변 육지 11,275점이 있다. 검증 표본은 도쿄만 안쪽 −16m, 우라가 수로 −31m, 구주쿠리 앞바다 −65m, 보소 남동쪽 외해 −2,848m였다. 이 값은 표본점의 격자 고도다. 재현용 데이터·원본별 SHA-256 및 후보점의 값은 [marine-provenance.json](marine-provenance.json)에 있다. 실제 수심 읽기에는 사용할 수 없는 바다 셀에 값을 채우지 않는다. 별도 해수면 오브젝트는 해안의 해상도가 다른 두 격자 사이로 배경이 보이지 않도록 관측된 색을 2.5km 이내의 틈 밑으로만 연장한다. 보간된 색을 수심으로 읽을 수는 없다. 양수나 0m인 ETOPO 셀과 행정상 육지는 수심 읽기에서 제외했다. 해수면 속 물의 색은 수심과 해안 거리 기반 미술 처리이며 위성 그 자체, 흐름, 파고, 탁도, 조위가 아니다. 해저 지형에서 클릭한 값은 표시 격자의 삼각형 보간값을 축 보정한 값이다. **항해·수상 활동의 안전 판단에 사용하지 않는다.**

## Blender 장면과 브라우저 레이어

```mermaid
flowchart LR
  S["NOAA ETOPO GeoTIFF"] --> A["WGS84 범위·샘플 체크"]
  M["N03 4개 행정 폴리곤"] --> A
  A --> D["컨텍스트 육지와 음수 수심 분리"]
  D --> B["해저 형상 · 실수치의 2.5배 표현"]
  D --> W["수심·해안 거리 색상과 장식용 해수면"]
  B --> L["블렌더 + 별도 GLB"]
  W --> L
  L --> U["정적 뷰어: 해수면 / 해저 지형"]
  A -.-> P["도쿄만·우라가·구주쿠리·태평양 기준점 검증"]
  classDef blue fill:#163f57,color:#ffffff,stroke:#74c2c8;
  class S,B,W,U blue;
```

웹은 기존 치바 지형을 먼저 그리고, 해양 GLB를 별도 전송으로 가져온다. 오브젝트별 메타데이터를 확인한 뒤 화면에 추가하므로 서빙이 지연되어도 시정촌·철도 기능과 기존 개략 지형은 남는다. 메뉴에서 현 전체, 산반제, 후쓰곶, 이누보사키, 구주쿠리, 다테야마만 중심으로 이동할 수 있다. 지정 좌표는 해당 해안을 보기 위한 전경 중심이고 등대의 측량 위치나 세부 해변 안내가 아니다.

| 도쿄만과 도쿄·가나가와 쪽 반대편 해안 | 보소 남동쪽 해저 지형 | 구주쿠리 앞 대륙붕 |
| --- | --- | --- |
| ![도쿄만 해수면](renders/tokyo-bay-water.jpg) | ![보소와 태평양 해저](renders/boso-pacific-relief.jpg) | ![구주쿠리 앞 해저](renders/kujukuri-shelf.jpg) |

## 제대로 된 타일인지 확인한 과정

NOAA의 파일 이름에서 N30은 해당 파일의 **상단 위도 30도**를 뜻한다. 처음 확인한 N30 파일은 치바를 포함하지 않았다. 넘파이의 음수 인덱스가 행 맨 뒤부터 접근하는 동작 때문에, 인덱스 하한을 확인하지 않으면 오류 대신 전혀 다른 곳의 수치가 나올 수 있었다. 공식 GeoTIFF 경계와 기준점을 함께 검사해서 N45E135로 교체했다. 재현 코드에는 행·열 상하한 검증과 얕은 도쿄만·깊은 태평양 두 기준점의 물리적 범위를 동시에 검사하는 중단 조건을 남겼다.

## 재현

아래 경로에 [marine-provenance.json](marine-provenance.json)의 URL 그대로 받은 GeoTIFF를 `etopo.tif`, N03 원본을 `n03-08.zip`, `n03-12.zip`, `n03-13.zip`, `n03-14.zip` 이름으로 준비한다.

```sh
python tooling/prepare_marine.py --cache /path/to/marine-sources
# 두 번째 명령은 기존 치바현 Blender 파일에 해양 레이어만 추가한다.
blender -t 4 -b blender/chiba-prefecture.blend --python-exit-code 1 -P tooling/build_marine.py -- --render-marine
npm run build
npm run verify
python -m unittest discover -s test
```

현재 단계는 현 전체 해안을 둘러싼 지역 규모의 지형과 수심이다. 1m 이하 해안 구조물, 실시간 조석·파도, 갯골, 해저 시설은 복원하지 않았다. 특히 산반제의 실제 조간대 특성을 분석할 때는 지도 화면의 색이 아니라 [환경성 해역 자료](https://www.env.go.jp/en/nature/biodic/kaiyo-hozen/kaiiki/engan/12207.html)를 확인해야 한다.
