# 옛 호타 저택과 사쿠라 정원 · 2026-11-28 개발기

사쿠라성터 남동쪽의 **옛 호타 저택(旧堀田邸)과 사쿠라 정원**을 추가했다. 현관·접객·거실·서재·욕실 다섯 동을 각각 Blender 메시로 제작했다. 정원에는 잔디의 넓은 여백을 두고, 가장자리의 숲, 다듬은 소나무, 자갈길, 석등과 바위를 배치했다. 공개 자료를 바탕으로 만든 현존 외관 모델이며 모든 치수와 재질을 실측한 것은 아니다.

![옛 호타 저택 다섯 동과 사쿠라 정원의 Blender 조감](renders/sakura-hotta-garden.jpg)
![사쿠라 정원에서 바라본 호타 저택의 기와 처마·구리 차양·툇마루와 석등](renders/sakura-hotta-veranda.jpg)

## 건물 다섯 동을 구분한 근거

시의 [문화재 안내](https://www.city.sakura.lg.jp/tourism/2/13040.html)는 옛 호타가 주택의 국가지정 건물 일곱 동을 구분한다. 이 중 본채를 이루는 다섯 동의 공개 외관을 모델에 넣었다. **토장(土蔵)과 문지기 숙소(門番所)는 지정 기록은 확인했지만, 지도 외곽을 확실히 식별하지 못해 모델에서 제외했다.** 공개 배치도를 참조했지만 실내 방·가구나 출입 안내를 넣지 않았다.

| 동 | 문화재 기록 건축면적 | 장면에서 구현한 구별점 |
| --- | ---: | --- |
| [현관동 玄関棟](https://kunishitei.bunka.go.jp/heritage/detail/102/00004043) | 181.64㎡ | 동쪽 접속부와 목조 입면, 회색 기와. 인접 현관·통로 단차는 근사. |
| [접객동 座敷棟](https://online.bunka.go.jp/heritages/detail/202959) | 95.02㎡ | 남쪽 정원을 향해 돌출된 기와 지붕, 녹청색 구리 차양, 창살과 목재 툇마루. |
| [거실동 居間棟](https://online.bunka.go.jp/heritages/detail/196690) | 109.07㎡ | 2층 높이를 읽을 수 있도록 상층 벽·창과 별개의 기와 지붕. 실측 층고는 없음. |
| [서재동 書斎棟](https://online.bunka.go.jp/heritages/detail/149231) | 36.36㎡ | 서쪽 꺾인 날개, 별도의 기와·구리 차양과 밝은 창호. |
| [욕실동 湯殿](https://online.bunka.go.jp/heritages/detail/191873) | 23.14㎡ | 동쪽 독립 윤곽과 낮은 기와지붕. 서쪽의 짧은 연결부는 근사. 기록 연대는 1911년 무렵이다. |

[토장 40.08㎡](https://online.bunka.go.jp/heritages/detail/158575)과 [문지기 숙소 28.09㎡](https://online.bunka.go.jp/heritages/detail/124844)는 후속 외관 확인 대상이다. 고유 부속동을 이웃 시설과 혼동해서 넣지 않았다.

## 지표와 정원, 제작 과정

- [국토지리원 표고 타일](https://maps.gsi.go.jp/development/demtile.html)에서 370×370m, 5m 격자 5,625점(3.04–34.59m)을 읽었다. GSI 벡터에서 선택지 주변의 도로 중심선 33개를 높이로 투영했다. 도로 폭은 지도 분류에 따른 근사, 정원길 선형은 외관 자료를 별도로 해석한 결과다.
- [시의 평면 그림](https://www.city.sakura.lg.jp/material/files/group/61/kyuhottateiworksheetkaisetsu.pdf#page=3)은 북쪽을 위로 한 항공 지도와 같은 방향이 아니었다. 욕실이 동쪽으로 떨어지고 접객동이 정원 쪽으로 돌출되는 점, 거실동 동쪽과 현관의 접속이 일치하도록 방향을 해석했다. GSI 본체 집합(697.55㎡)을 16° 회전한 제작 좌표에서 지붕부 네 구역으로 나눴으며, 별도 욕실 윤곽(43.56㎡)을 그대로 유지했다. 겹쳐 가려지는 지붕과 연결부가 있는 지도 수평 면적은 문화재 기록의 다섯 동 건축면적 합계 445.23㎡와 다른 지표다. 내부의 구분선은 측량 자료가 아니다.
- [시의 정원 설명](https://www.city.sakura.lg.jp/soshiki/bunkaka/bunkazai/sisetsu/hotta/3708.html)에 나온 잔디 광장과 사면의 관계를 유지했다. 잔디와 숲을 서로 다른 높이의 평면으로 겹치지 않고 같은 DEM 위에서 재질·분포를 바꿨다. 개별 수목 식재 위치와 소나무 가지 구성, 석등, 바위 및 자갈길 배치는 대표 모델이지 조사 목록이 아니다. 시의 외관 사진과 GSI 항공영상은 육안 대조용에 그쳤으며, 리포나 Blender에 복제하지 않았다.
- 첫 근접 렌더에서는 나무가 입면을 가리고 얇은 포장 가장자리가 떠 보였다. 지상 카메라를 옮기고 폭을 넓혀 처마·툇마루를 함께 보이게 했다. 경로는 꺾인 점을 짧은 곡선으로 잇고, 옆면을 지면 아래로 내리고 포장 높이를 낮춰 검은 틈을 닫았다. 기와의 작은 반복 단면과 구리 차양 이음매도 추가했다. 웹 GLB에는 기하와 색을 남기고, Blender에서 쓰는 재질의 미세 요철은 웹에 전송하지 않는다.

출처 표기: **出典：国土地理院「地理院タイル（標高タイル・ベクトルタイル）」を加工して作成**. [이용 조건](https://www.gsi.go.jp/kikakuchousei/kikakuchousei40182.html)과 [파생 입력의 원본 주소·SHA-256](../blender/sakura/hotta-residence.json)을 참조한다.

## 같은 모양을 유지한 웹 최적화

정원 소나무 7개와 주변 수목 196개를 Blender에서 **세 개의 공유 메시**로 만들었다. 웹 GLB에서만 EXT_mesh_gpu_instancing으로 묶고, Blender 원본은 편집 가능한 위치·회전·배율을 유지한다. 이 최적화 때문에 줌 단계에서 나무가 다른 종으로 바뀌지는 않는다. 상세 GLB는 선택할 때만 내려받고, 광역 지면과 내려받은 상세 지면 사이를 디더 패턴으로 전환한다. 근접 카메라의 충돌 대상으로 지형, 지붕·벽·기단과 보행로를 포함하고 수관은 제외했다.

~~~mermaid
flowchart LR
  A["GSI 표고·외곽"] --> C["370 m 지형과 두 외곽"]
  B["사쿠라시 배치·문화재 기록"] --> C
  C --> D["Blender: 5개 동 + 정원"]
  D --> E["Cycles 1440 × 900"]
  D --> F["GLB: 수목 3개 메시 × 203 배치"]
  F --> G["뷰 선택 시만 로드 · 지형 경계 전환"]
~~~

| 동일 카메라 Chromium SwiftShader 시험 | 일반 GLB | GPU 인스턴싱 |
| --- | ---: | ---: |
| GLB 파일 크기 | 1,391,500 B | 1,353,656 B |
| 개체대로 펼친 삼각형 | 275,784 | 275,784 |
| WebGL 호출, 1280px/390px | 264회/264회 | 64회/64회 |

채널 차이가 3/255를 넘는 픽셀은 1280px 21개(0.00181%), 390px 2개(0.00100%)였다. 첫 화면에서 0회, 상세 선택 시 1회, 초기화한 뒤 뒤로 돌아오면 재요청 0회다. 실제 모바일 FPS·배터리·VRAM을 잰 것은 아니다. 빌드·타입 검사, Node 34개, Python 16개를 통과했고 Blender 원본을 다시 열어 카메라 및 외부 이미지 파일 의존성 없음도 확인했다.

## 재현

[.blend](../blender/sakura/hotta-residence.blend) · [웹 GLB](../public/assets/sakura/hotta-residence.glb) · [무가 저택 거리](SAKURA-SAMURAI-STREET.ko.md)

~~~sh
# 원본 공개 타일부터 재가공하는 경우
python -m pip install mapbox-vector-tile shapely Pillow
python tooling/prepare_sakura_hotta.py

# 로컬 파생 JSON만 사용할 때는 외부 네트워크가 필요 없다.
blender -b --python-exit-code 1 --python tooling/build_sakura_hotta.py
CHIBA_HOTTA_EXPORT_ONLY=1 CHIBA_HOTTA_INSTANCING=0 CHIBA_HOTTA_OUTPUT=/tmp/hotta-plain blender -b --python-exit-code 1 --python tooling/build_sakura_hotta.py
npm ci
npm run verify
npm run build
~~~
