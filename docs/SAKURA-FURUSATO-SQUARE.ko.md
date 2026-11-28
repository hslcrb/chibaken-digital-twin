# 사쿠라 후루사토 광장 · 풍차와 사란카 사이

[아틀라스 상세 경로](https://twin.chibaken.rhee.life/?view=sakura-furusato-square) (웹 배포 후) · [Blender 원본](../blender/sakura/furusato-square.blend) · [GLB](../public/assets/sakura/furusato-square.glb) · [가공 입력과 타일 SHA-256](../blender/sakura/furusato-square.json)

![후루사토 광장의 풍차와 사란카, 하천과 밭의 Blender 조감](renders/furusato-square.jpg)

![붉은 기와와 흰 박공, 짙은 목조 외벽을 재현한 사란카 입구](renders/saranka-porch.jpg)

## 어떤 시점을 보여줍니까?

**재정비 전 외관의 참조 장면입니다.** 사쿠라시의 [2025년 1월 실무자료 제2절·그림 1](https://www.city.sakura.lg.jp/material/files/group/44/01_jissiyouryou.pdf)에 수록된 기존 배치와 [시설 외관 사진](https://www.city.sakura.lg.jp/soshiki/sakuranomiryoku/330/roketi/5590.html), 공공 항공사진을 비교했습니다. [2026년도 시 공지](https://www.city.sakura.lg.jp/tourism/3/17052.html)와 [2026년 10월 시 공지](https://www.city.sakura.lg.jp/soshiki/seikatsukankyoka/245/16071.html)는 공사 및 행사 변경을 별도로 안내합니다. 이 장면은 방문 안내가 아니고 예정된 확장 주차장·시설을 완공 모델로 넣지 않았습니다.

| 구분 | 확인한 내용 | 표현의 한계 |
| --- | --- | --- |
| 풍차 · De Liefde | 이전 풍차 모델을 같은 WGS84 기준점(35.741339°N, 140.201669°E)에 그대로 사용. 현장 표고 격자를 읽어 접지 | 세부 방향·지형 접합 근사. [풍차 출처와 제원](SAKURA-LIEFDE.ko.md) |
| 사란카 · 佐蘭花 | 도시 목록의 목조 관리동 198㎡, GSI 지도 지붕 윤곽 약 248.29㎡, 외관의 붉은 기와·흰 박공·짙은 벽·낮은 차양과 포치 | 지도 윤곽 면적을 연면적이나 실제 벽체 면적으로 쓰지 않음. 기와, 창호, 기둥·처마 치수와 색은 추정. 실내 제외 |
| 지형·수변 | 420×420m, 5m 간격 85×85 GSI DEM 7,225개 표본(1.32–5.41m). 큰 수면 폴리곤 49,059.99㎡를 가공 | 1.49m는 시각 기준 수위, 표고만으로 실제 수심·수위는 알 수 없음. 작은 연못, 교량, 부두와 실시간 수면은 미구현 |
| 길·경작지 | 33개 지도 도로 조각을 분리하고 항공사진과 대조한 보행로와 화단 윤곽을 추가 | 도로 폭은 지도 등급 근사. 식재 종류·밀도, 포장과 밭 이랑은 제작상 추정. 살아 있는 식재 현황이 아님 |

地理院タイル（標高タイル）・国土地理院ベクトルタイル提供実験データを加工して作成. [지도 벡터](https://maps.gsi.go.jp/development/vt.html), [표고 타일](https://maps.gsi.go.jp/development/demtile.html), [항공 레이어](https://maps.gsi.go.jp/development/ichiran.html#seamlessphoto), [이용 규약](https://www.gsi.go.jp/kikakuchousei/kikakuchousei40182.html). 2026-11-28 조회. 시 사진·도면 이미지, GSI 원본 타일과 항공사진은 재배포하지 않습니다.

## 어떻게 만들었습니까?

```mermaid
flowchart LR
  A["시의 기존 배치 · 외관과 GSI 표고/지도"] --> B["미터 좌표 · 건물과 물 윤곽"]
  B --> C["육상·수면 분리 · 등급별 노면 · 목조 외피"]
  C --> D["Blender 편집용 원본과 두 스틸"]
  C --> E["기와 3개 재질 배치 · 수변 원형 메시 2종"]
  E --> F["GLB 선택 전 0회 · 선택 시 1회"]
  F --> G["전역 지형 ↔ 상세의 모서리 전환"]
```

- 같은 DEM의 삼각형 보간으로 풍차 기단과 도로를 붙였습니다. 수면과 닿는 육상 삼각형만 잘라 새 경계를 내고, 그 외에는 기존 표본 인덱스를 유지했습니다. 수면은 따로 내보내므로 보행 충돌면으로 쓰지 않습니다.
- 예비 렌더에서 도로가 꼭짓점에서 분리됐습니다. 중심선의 양쪽 접선을 함께 써 같은 이음점을 공유하도록 바꿨습니다. 원본 지도에서 실제로 분리된 도로 조각은 임의 연결하지 않았습니다.
- 기와는 세 색상 배치로 모으고, 지면에 내려앉는 수변 잎 메시 180개는 두 공유 원형으로 내보냈습니다. 외부 래스터나 카메라를 향하는 빌보드를 넣지 않았습니다.
- 브라우저의 첫 안은 상세 지면만 투명하게 페이드해 물 쪽에 직선 경계가 남았습니다. 상세 땅·수면과 지역 지형에 같은 좌표와 스크린 표본을 쓰는 상보 마스크를 넣고, 도로 꼬리도 상세 마스크에 넣었습니다. 두 표면의 높이가 달라도 한쪽이 통째로 가려지지 않습니다. 전환대에서 미세한 점무늬가 보일 수 있습니다. 후나바시·기존 마을 전환 방식에는 적용하지 않았습니다.

## 재현과 검증

```sh
# Python + Pillow + Shapely 2.2 + mapbox-vector-tile 2.2
python tooling/prepare_furusato_square.py
blender -b -t 6 -P tooling/build_furusato_square.py
npm ci
npm run build
npm run verify

# 같은 좌표/재질/카메라에서 인스턴싱만 끈 비교본
mkdir -p /tmp/square-plain
CHIBA_SQUARE_INSTANCING=0 CHIBA_SQUARE_EXPORT_ONLY=1 CHIBA_SQUARE_OUTPUT=/tmp/square-plain \
  blender -b -t 6 -P tooling/build_furusato_square.py
```

Vite 프로덕션 빌드와 31개 테스트에서 경로, 측정 표고, 필수 메시 노드, GPU 확장과 수면의 비충돌을 확인했습니다. Chromium/SwiftShader의 두 뷰포트에서 같은 화면에 들어가 WebGL2 네 draw API의 호출을 셌습니다. 지도에서 최초 선택 전 0회, 선택 시 1회, 리셋·브라우저 뒤로가기 후 추가 0회였습니다. 수변 메시 비교 결과는 아래와 같습니다.

| 같은 모델 A/B | 인스턴싱 끔 | 인스턴싱 켬 |
| --- | ---: | ---: |
| GLB 바이트 | 1,558,384 | 1,523,744 |
| GLB 프리미티브 제출 단위 | 207 | 29 |
| 전개 삼각형 | 42,006 | 42,006 |
| 1280px WebGL 호출 | 201 | 33 |
| 390px WebGL 호출 | 202 | 33 |

33회에는 일반 31회와 인스턴스 호출 2회를 포함합니다. 같은 카메라 캡처의 RGB 채널 차이가 3/255를 넘는 픽셀 비율은 두 뷰포트 모두 0.001% 미만입니다. 차이는 이 장면의 제출 횟수이며 운영 사이트의 속도·모바일 FPS·배터리 개선을 의미하지 않습니다. Vite의 기존 Three.js 번들 크기 알림은 남아 있습니다.
