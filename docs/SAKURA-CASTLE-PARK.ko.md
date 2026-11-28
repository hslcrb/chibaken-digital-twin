# 사쿠라성터 공원과 국립역사민속박물관

[아틀라스 상세 경로](https://twin.chibaken.rhee.life/?view=sakura-castle-park) (웹 배포 후) · [Blender 원본](../blender/sakura/castle-park.blend) · [GLB](../public/assets/sakura/castle-park.glb) · [가공 데이터와 타일 SHA-256](../blender/sakura/castle-park.json)

![혼마루 터, 물해자와 현대 박물관을 함께 보는 조감](renders/sakura-castle-park.jpg)

![우마다시의 마른 해자와 국립역사민속박물관 외피](renders/sakura-umadashi.jpg)

## 성이 아니라 성터를 담았습니다

[사쿠라시 공원 설명](https://www.city.sakura.lg.jp/soshiki/koenryokuchika/3/13/4609.html)과 [산책 지도](https://www.city.sakura.lg.jp/material/files/group/44/sakurajyousi_sansakumap.pdf)는 현존하는 천수각 터·토루, 마른 해자인 우마다시, 물해자, 우바가이케의 위치를 구분합니다. [시 교육 자료](https://www.city.sakura.lg.jp/material/files/group/1/bukeyashiki_worksheet.pdf)와 대조하여 사라진 성곽 건물을 넣지 않았습니다. 북동쪽 건물은 1983년 개관한 [현대 국립역사민속박물관](https://www.rekihaku.ac.jp/about/)입니다.

| 구분 | 측정·지도 근거 | 근사 표현 |
| --- | --- | --- |
| 공원 지형 | 820×820m, WGS84 원점 140.21725°E, 35.72330°N. GSI 5m 간격 165×165 표고 표본, 1.39–37.36m | 원점은 장면 좌표 기준, 지표의 잔디·토양색은 저작 모델 |
| 우마다시 마른 해자 | 격자의 횡단선 높이 31.09→28.12→32.68m. 기존 지표를 자르거나 임의 성벽을 만들지 않음 | 표본 사이 삼각형 보간만 사용. 제시한 수치는 관측 횡단선이지 최대 깊이가 아님 |
| 물해자와 연못 | GSI 벡터와 시 지도를 교차 확인한 12,936㎡ 물해자와 약 2,414㎡ 우바가이케 윤곽 | 수심 미측정, 표시는 낮은 표고를 완만하게 연결한 해자 기준면 및 9.77m 연못 기준면. 수위나 수문 상태를 말하지 않음 |
| 현대 박물관 | 본관 기본 지도 윤곽 약 13,814.74㎡. [2026 요람 5쪽(PDF 7쪽)](https://www.rekihaku.ac.jp/assets/upload/book/youran/youran_pdf_2026.pdf#page=7)의 전체 시설 건축면적 18,435㎡와 구분 | 지붕 중정, 두 층차, 옅은 외장과 어두운 띠창은 공개 외관에서 잡은 특징. 각 높이·창호·외장 상세, 부속동과 실내는 실측이 아님 |
| 길과 숲 | 지도 도로 147개 조각과 사진을 보며 별도 추적한 보행로 4개 | 폭·포장 종류·수목의 개체 위치와 종은 시각적 근사. 사적 출입이나 현재 통행 안내를 제공하지 않음 |

地理院タイル（標高タイル）・国土地理院ベクトルタイル提供実験データを加工して作成. [표고 타일](https://maps.gsi.go.jp/development/demtile.html), [공개 벡터 타일](https://maps.gsi.go.jp/development/vt.html), [공개 항공사진](https://maps.gsi.go.jp/development/ichiran.html#seamlessphoto), [이용 규약](https://www.gsi.go.jp/kikakuchousei/kikakuchousei40182.html). 2026-11-28 조회. 공개 자료의 위치와 물리적 특징을 참고하되 시·박물관 이미지나 GSI의 원본 사진·지도 타일은 저장소에 넣지 않았습니다.

## 지형을 훼손하지 않는 방법

```mermaid
flowchart LR
  A["5m GSI 표고"] --> B["같은 1× 스케일의 육상 메시"]
  C["시 산책 지도와 GSI 물 윤곽"] --> D["물해자·연못 별도 메시"]
  C --> B
  E["박물관 시설 평면과 지도 윤곽"] --> F["중정 제외한 현대 외벽·지붕"]
  B --> G["Blender 원본과 Cycles 스틸 2장"]
  D --> G
  F --> G
  G --> H["상세 로드: 땅·도로 페이드, 물은 비충돌"]
```

수변 경계는 육상 삼각형을 물 폴리곤으로 자르고, 나머지 원본 정규 측정 격자는 그대로 썼습니다. 53,490개 육상 삼각형이 만들어졌습니다. 물해자의 표시 높이를 한 수평면으로 고정했던 시험에서는 긴 물해자의 일부가 직벽처럼 보여, 표고의 낮은 쪽 표본을 따라 완만한 물면을 따로 만들었습니다. 수심을 재현한 것이 아닙니다. 작은 표고 불일치는 접속면으로 닫았습니다.

박물관 지붕은 지도상 중정을 유지하는 제약 델로네 분할을 썼습니다. 낮은 접근 동과 더 높은 본관을 나누되, 두 지붕 면적의 합계가 원래 윤곽과 0.15㎡ 이내에서 보존되는지 확인했습니다. 긴 외벽 하단은 정점 끝만 쓰지 않고 가장자리 높이를 추가로 샘플링해 떠 보이는 구간을 줄였습니다. 첫 근접 렌더의 앞부분이 카메라에 잘렸기 때문에 화면 축척을 유지한 채 촬영 위치를 피사체에서 뒤로 뺐습니다.

숲은 울퉁불퉁한 가지와 겹친 잎 무리의 Blender 원형 3개를 648곳에 링크했습니다. 잔디길·해자·건물과 겹치지 않으며, 전경에서 멀어져도 이 모델에서 수종 모양이나 위치를 바꾸지 않습니다. 이 단계는 반복 형상 제출 최적화이며 별도 거리 LOD는 아직 없습니다. 물 표면과 나무는 비행 충돌에 포함하지 않았고, 건물 외피와 측정 지형은 충돌을 유지합니다.

## 재현과 테스트

```sh
# Python + Pillow + Shapely 2.2 + mapbox-vector-tile 2.2
python tooling/prepare_sakura_castle.py
blender -b -t 6 -P tooling/build_sakura_castle.py
npm ci
npm run build
npm run verify
python -m unittest discover -s test

mkdir -p /tmp/sakura-park-plain
CHIBA_CASTLE_INSTANCING=0 CHIBA_CASTLE_EXPORT_ONLY=1 CHIBA_CASTLE_OUTPUT=/tmp/sakura-park-plain \
  blender -b -t 6 -P tooling/build_sakura_castle.py
```

| 같은 모델, 같은 카메라 | 인스턴싱 끔 | 인스턴싱 켬 |
| --- | ---: | ---: |
| GLB 크기 | 2,572,644 B | 2,447,112 B |
| GLB 프리미티브 제출 단위 | 660 | 15 |
| 전개 삼각형 | 435,148 | 435,148 |
| Chromium 1280px 화면 WebGL 호출 | 575 | 19 |
| Chromium 390px 화면 WebGL 호출 | 605 | 19 |

19회는 일반 호출 16회와 인스턴스 호출 3회를 합한 수입니다. 소프트웨어 GPU의 가까운 고정 시점에서 RGB 차이가 3/255를 넘는 픽셀은 두 화면 모두 0.003% 미만이었습니다. 화면 크기에 따른 기존 가시 영역 차이로 기준 드로우 수가 다릅니다. 인스턴싱은 제출 횟수를 줄이지만 삼각형 수 자체는 변하지 않습니다. 브라우저 첫 지도에서 선택 전 요청 0, 장면 선택 시 요청 1, 리셋 뒤 뒤로가기로 돌아왔을 때 추가 요청 0회였고 콘솔 오류는 없었습니다.

TypeScript·Vite 빌드, Node 32건과 Python 16건을 통과했습니다. 운영 FPS, 모바일 실기기, 배포 상태 대신 해당 로컬 화면과 공개 소스 커밋을 검증했습니다. 다음에는 박물관 입구 상세, 도시권 식생의 거리 가시성 비용, 운용 사이트 적용 여부를 확인해야 합니다.
