# 니에몬지마와 후토미: 보소반도 남쪽 암반 해안

[공개 3D 장면](https://twin.chibaken.rhee.life/coast.html?site=niemonjima) · [Blender 원본](../blender/coast/niemonjima.blend) · [표고·지도 추적 데이터](../blender/coast/niemonjima-terrain.json)

가타카이에서 너른 모래사장을, 뵤부가우라에서 긴 해식 절벽을 살펴봤다. 니에몬지마 장면은 두 지형과 다른 남부 보소의 작은 암반 섬을 다룬다. 섬과 후토미 육지 사이의 물길, 섬 남쪽에 이어지는 여와 얕은 암초의 관계를 한 장면에 담았다. 가모가와시가 안내하는 섬의 면적은 약 3만 ㎡다. 이는 문화관광 자료의 수치이고 모델에서 근사한 바닷가 윤곽의 면적을 실측한 결과가 아니다.

| 섬과 남쪽 암반 | 후토미 본토와 섬 사이 |
| :---: | :---: |
| ![니에몬지마 암반, 숲, 바다를 비교하는 가까운 Blender 렌더](renders/niemonjima-island.jpg) | ![니에몬지마와 후토미 연안 수로를 함께 본 Blender 렌더](renders/niemonjima-overview.jpg) |

## 자료와 모델이 서로 가리키는 것

| 요소 | 근거와 정확도 |
| --- | --- |
| 육상 표고와 섬 언덕 | 일본 국토지리원 GSI `dem5a_png` 5m급 지형 타일을 z15에서 8m 간격으로 재표본화했다. 1.44×1.44km 구역의 181×181 셀에서 5,072점이 실측 자료를 가진다. 나머지 27,689점은 결측이며 0m로 채우지 않았다. 전체 측정 최대 표고는 75.25m이고 섬 기준점 표고는 4.13m이다. 두 높이 모두 장면의 값이며 섬 전체 최고점 제원이 아니다. |
| 주섬 윤곽·암초 네 곳·항구 | GSI 표준지도 z16의 네 타일에서 읽어 야외에 드러난 형상과 중심선을 손으로 추적했다. 기준점 35.076550°N / 140.104400°E와 미터 단위 국지 좌표를 일관되게 쓴다. 가까운 육지 물길의 바위색, 녹지 덩어리는 공개 관광 사진과 항공사진 사례를 참고했다. 암초의 높이, 항구 구조물의 폭·재료는 추정이다. |
| 수면·물결·수목 | 바다와 물가 접점까지 거리로 색을 바꿨다. 얕아 보이는 청록 띠는 **수심 데이터가 아니다**. 암반 주변 흰 물결, 자잘한 굴곡, 수목 높이·위치는 시각적 해석이다. Blender 전용 표면 굴곡 중 일부는 glTF에 내보내지 않으며, 웹은 정점 색과 지오메트리로 비슷한 색조를 구성한다. |

- [가모가와시 공식 관광 안내](https://www.city.kamogawa.lg.jp/site/kamogawa-kanko/850.html)와 [치바현 지정 명승 자료](https://www.pref.chiba.lg.jp/kyouiku/bunkazai/bunkazai/p421-001.html)는 실제 장소와 볼거리 확인용이다.
- [GSI 지도에서 장면 기준점 열기](https://maps.gsi.go.jp/#16/35.076550/140.104400/&base=std&ls=std&disp=1) 및 표고·지도 타일의 URL, SHA-256은 [입력 데이터 파일](../blender/coast/niemonjima-terrain.json)에 보관했다. 원본 지도 타일, 사이트 사진은 재배포하지 않는다.
- [니에몬지마 공식 관광 안내](https://www.niemonjima.net/)와 [보소타운 공개 항공·해상 사진](https://bosotown.com/archives/17201)은 질감 비교용이다. 해당 이미지를 GLB 텍스처로 넣지 않았다.

## 첫 렌더에서 발견한 문제와 수정

가장 큰 실수는 DEM 결측의 가장자리를 해안선으로 그대로 받아들인 것이었다. 해안선 자료와 DEM의 유효 셀은 해상도가 달라 첫 렌더에서 섬과 암반 윤곽 사이가 잘려 보였다. 높은 점을 임의로 만들거나 원 표고를 바꾸지 않고, 추적한 섬 아래에 높이 0.35m 미만의 별도 낮은 암반 상판을 추가했다. 가장 낮은 DEM 값 0.39m보다 낮기 때문에 실측 표고 메쉬를 유지한다. 바닷물 강조선은 여러 겹의 똑같은 평행선처럼 보여 빈도와 밝기를 줄였고, 카메라를 낮춰 물길 너머 섬의 기복을 읽을 수 있게 했다.

섬의 개인 거주지, 내부 동굴, 항로·운항 시간표는 넣지 않았다. 사각형 연구 구역 밖은 연속되는 실측 지형을 의미하지 않는다. 모델에 나오는 항구와 해수면은 항해·입도 안전 판단에 쓰지 않는다.

## 다시 만들기

1. `python tooling/prepare_coast.py --cache /tmp/niemonjima-dem --site niemonjima`로 표고 타일을 다시 취합한다.
2. GSI 표준지도 z16에서 x=58272 또는 58273, y=25941 또는 25942인 네 개 PNG를 `std-{x}-{y}.png` 이름으로 임시 폴더에 둔다. `python tooling/prepare_niemonjima.py /tmp/niemonjima-gsi`로 벡터 트레이스를 반영한다.
3. `blender -b --python-exit-code 1 --python tooling/build_coast.py -- --site niemonjima`로 Blender 파일, 웹 GLB, 렌더 두 장을 생성한다. `cp docs/renders/niemonjima-island.jpg public/assets/coast/niemonjima.jpg`로 WebGL 미지원 시 정지 이미지도 맞춘다.
4. `npm ci`, `npm run verify`, `npm run build`로 확인한다. 브라우저와 동일한 Three.js GLTFLoader 테스트에서 실제 표고 좌표와 GLB 정점을 대조하고, 물·암초·항구·육지 메쉬 분리와 이전 상세 뷰 업링크를 검증한다.
