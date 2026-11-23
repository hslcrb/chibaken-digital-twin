# 다테야마만과 유히 잔교: 도쿄만 입구 한쪽의 해안

[공개 3D](https://twin.chibaken.rhee.life/coast.html?site=tateyama) · [편집할 Blender](../blender/coast/tateyama.blend) · [입력 좌표와 출처 해시](../blender/coast/tateyama-terrain.json)

열린 태평양의 가타카이·니에몬지마와 달리, 이번 확대 구역은 보소반도 남서쪽 다테야마만을 향한다. 시 공식 안내에 따르면 유히 잔교는 해안도로부터 끝까지 약 500m이다. 이 수치는 원본 안내의 근사 길이이고, 항공사진 위에 추적한 모델의 모든 구간을 강제로 500m에 맞추지는 않았다. 가까운 시점에서 T자 잔교와 해안선의 관계를 보고, 조감에서는 만 쪽 방파제와 도시 쪽 지면까지 살펴볼 수 있다.

| 만에서 잔교 가까이 | 잔교 주변 해안과 시가지를 조감 |
| --- | --- |
| ![Blender에서 본 유히 잔교의 길고 가는 본체와 수면](renders/tateyama-pier.jpg) | ![다테야마만 해안의 잔교와 도시 조감 Blender 렌더](renders/tateyama-overview.jpg) |

## 어디까지 자료인가

- **지면:** 일본 국토지리원 GSI DEM5A를 z15에서 8m 간격으로 표본화했다. 해안 안내 시설 인근 34.989600°N / 139.854800°E를 기준으로 한 1.44km 정방형에 육지 18,775점(기준점 2.14m, 구역 안의 관측 최대 14.34m)이 있다. 나머지 13,986점을 0m로 바꾸지 않았다.
- **잔교와 해안:** GSI 표준지도와 정사사진 z16, 각 여섯 장을 같은 좌표에 놓고 대조했다. 정사사진에 보이는 T자의 본선과 두 날개를 각각 추적했다. 방파제 세 줄기와 모래 구간·연안도로도 기록했다. 갑판 높이·폭·난간·기둥은 보는 방향에 따라 실루엣을 가늠하는 단순 외관이며, 구조·항해·통행 안전의 근거가 아니다.
- **도시 쪽 배경:** 표준지도에 표시된 주황색 건물 윤곽 중 크기와 모양으로 분리 가능한 것만 벡터로 추출해 지붕 덩어리를 만들었다. 붙어 있거나 잘려 신뢰하기 어려운 윤곽은 제외했다. 지붕과 벽의 높이·색·형태는 눈높이에서 규모감을 비교하기 위한 연출이며, 건물 전수 조사나 실제 건축 데이터가 아니다. '나기사노에키' 공공 안내 시설도 외곽만 사용했다.
- **물:** 만의 잔물결은 지오메트리·정점색으로 표현한 정지 장면이다. 해안까지 거리에 따라 청록색을 더하지만 이 색은 수심이 아니다. 항해나 조수 예측, 선박 운항이나 내부 시설은 포함하지 않는다.

자료: [다테야마시 유히 잔교 안내](https://www.city.tateyama.chiba.jp/minato/page100023.html), [다테야마시 항만·풍경](https://www.city.tateyama.chiba.jp/minato/page100018.html), [연안 공공시설 설명](https://www.city.tateyama.chiba.jp/shoukan/page100145.html), [GSI 기준점](https://maps.gsi.go.jp/#16/34.989600/139.854800/&base=std&ls=std&disp=1), [GSI 표고 타일](https://maps.gsi.go.jp/development/demtile.html). 원본 항공사진 및 지도 타일은 배포본에 넣지 않았다. 출처: **国土地理院「地理院タイル（標高・標準地図・全国最新写真）」を加工して作成**.

## 렌더에서 고친 것

첫 렌더는 잔교가 정확하게 배치되어도 주변 지면이 텅 비어 단독 모형처럼 보였다. 지면 자체에 높이값을 꾸며 넣지 않고, 지도에서 얻은 시가지 외곽만 독립 메쉬로 배치해 거리와 규모를 비교할 수 있도록 했다. 끊어진 콘크리트 블록처럼 보이던 연안도로는 같은 추적선 위의 연속 메쉬로 바꿨다. 건물과 잔교까지 부드럽게 셰이딩해 모서리가 둥글게 보인 것도 수정했다. 각진 외관에만 각 면의 노멀을 사용했고 지형과 바다는 기존처럼 부드럽게 유지했다. 자료가 끝나는 곳에서 갑자기 높이값을 이어 만드는 대신, 카메라에 연구 구역 안의 잔교·도시·수면을 함께 담았다.

## 다시 만들기

1. `python tooling/prepare_coast.py --cache /tmp/tateyama-dem --site tateyama`로 표고를 수집한다.
2. GSI z16의 x 58226–58228, y 25960–25961의 `std-{x}-{y}.png`, `seamlessphoto-{x}-{y}.jpg` 파일을 임시 폴더에 받은 뒤 `python tooling/prepare_tateyama.py /tmp/tateyama-gsi`로 지도 트레이스와 주변 윤곽을 정리한다.
3. `blender -b --python-exit-code 1 --python tooling/build_coast.py -- --site tateyama`로 Blender, GLB, 렌더를 생성한다. `cp docs/renders/tateyama-pier.jpg public/assets/coast/tateyama.jpg`로 WebGL 미지원용 스틸을 등록한다.
4. `npm ci && npm run verify && npm run build`로 확인한다. Three.js에 GLB를 실제로 로드해 각 육상 표고를 입력과 비교한다. 모든 잔교 끝점이 바다 위 독립 메쉬에 남았는지, 기존 장면들과 새 링크가 함께 유지되는지도 검사한다.
