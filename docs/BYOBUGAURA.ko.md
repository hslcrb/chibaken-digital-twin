# 뵤부가우라 해식 절벽 · Blender 제작 기록

[웹에서 보기](https://twin.chibaken.rhee.life/coast.html?site=byobugaura) · [Blender 원본](../blender/coast/byobugaura.blend) · [표고·선형·자료 목록](../blender/coast/byobugaura-terrain.json)

치바현 북동쪽 태평양 해안에 서 있는 뵤부가우라의 남향 절벽입니다. 조시시와 조시 지오파크 자료에서 약 10km에 이르는 해식 절벽을 설명하지만, 이 작업은 조시 마리나 서쪽 **1.44km 정방형**의 일부 구간만 재현합니다. 웹에서는 드래그로 해안의 굴곡을 돌려보고, **지층 가까이**와 **해안 조감**으로 같은 모델을 두 높이에서 봅니다.

## 실제 Blender 스틸

| 절벽 사면의 지층 | 태평양 쪽 조감 |
| --- | --- |
| ![해식 절벽의 띠무늬를 살펴본 Blender 장면](renders/byobugaura-strata.jpg) | ![절벽, 연안과 산책로, 외해의 관계를 본 Blender 장면](renders/byobugaura-overview.jpg) |

## 무엇에 근거했나

| 입력 | 모델에서 사용한 내용 | 구분 |
| --- | --- | --- |
| [국토지리원 DEM5A](https://maps.gsi.go.jp/development/demtile.html) | z15를 읽어 8m 간격 181×181 격자 구성. 유효 표고 19,555개, 빈 표본 13,206개, 현 구역 표본의 최고값 48.15m. | 실제 표고를 그대로 저장·내보낸다. 최고값은 **절벽 높이**가 아니며, 10km 전체의 자료도 아니다. |
| [국토지리원 표준 지도와 최신사진(심리스)](https://maps.gsi.go.jp/development/ichiran.html) | 각각 3×3 모자이크를 비교해 해안선·절벽 기준선·산책로와 돌제의 방향을 추적. 데이터에 18개의 URL·SHA-256 보존. | 선형은 눈으로 찍은 참조점이다. 지도·사진 원본의 픽셀을 GLB, Blender 파일이나 렌더에 넣지 않았다. |
| [조시시 문화재·지오파크 안내](https://www.city.choshi.chiba.jp/edu/sg-guide/page210147.html) · [조시 지오파크의 지질 해설](https://www.choshi-geopark.jp/geosite/22/index.html) · [치바현 관광 사진](https://maruchiba.jp/photo/detail_2702.html) | 침식 사면의 노출된 해양 퇴적층과 위쪽 관동 로엄층의 차이, 산책로·소파 시설의 외관 이해. | 셰이더의 층별 경계와 띠 간격은 실측 지질도가 아니다. 레퍼런스 링크에서 바위의 실제 무늬를 확인할 수 있다. |
| Blender에서 만든 시각층 | 모래·자갈 띠, 격자 표고 사이의 작은 절벽 하단 공백, 산책로 폭과 표면, 소파 블록, 파도와 백파. | 해안선 안쪽의 보완부는 실측면과 분리. 수심·조위·파고·시설 운영이나 통행 안전은 제공하지 않는다. 내륙 저수지 3곳의 수면 높이는 주변 둑 기준 근사다. |

## 시행착오와 해결

1. **등대나 건축물처럼 높이 하나를 넣으면 지형이 왜곡된다.** 지오파크 전체의 낙차 범위나 소개문에 나온 값을 이 구역 전체에 일률 적용하지 않았습니다. 먼저 한 변 1.44km 표고를 가져온 뒤 국토지리원 표준지도·정사사진과 비교해 공백과 가파른 사면이 생기는 곳을 봤습니다.
2. **띠무늬를 땅 전체에 붙이면 절벽이 아니라 지도에 색칠한 것처럼 보인다.** 해안을 바라보는 급사면 중 절벽 기준선과 가까운 면만 찾고, 떨어져 있는 작은 고립 면은 빼냈습니다. 생성한 1024×512 텍스처는 동서 거리와 고도에 정렬했습니다. 밝은 층과 어두운 퇴적띠에 균열·풍화의 변화를 주되, 실제 광물·층서 조사 결과로 표기하지 않았습니다. 8m 셀 경계를 따라 분류한 암반 윗선은 확대 시 각지게 보일 수 있습니다.
3. **DEM의 빈 표본을 바다로 보이게 두면 해안 경계가 톱니가 된다.** 지도 경계에 이어지는 일부 하단을 별도 메시로 보완했습니다. 이 메시가 기존 표고를 고치거나 재래식 수심 자료를 대체하지 않습니다. 소파 암석 크기와 산책로 표면도 별도 시각층입니다. 내륙 공백 중 지도와 정사사진에 실제로 물이 보이는 세 곳은 해수면이 비치는 구멍이 아니라, 주변 둑 표고를 참고한 별도 담수면으로 표현했습니다.
4. **Three.js에서 단일 표준 재질과 두 재질의 로딩 결과가 달라진다.** 같은 고도 자료라도 다중 재질 장면은 Three.js가 Mesh가 아닌 Group으로 올립니다. 종전 뷰어의 클래스 조건은 정상 GLB를 오류 처리했을 것입니다. 이제 노드의 유효 표고 개수 메타데이터로 원형을 찾습니다. 테스트가 실제 Loader로 뵤부가우라의 Group과 앞선 가타카이의 Mesh를 모두 열고 두 경우를 검증합니다.
5. **낮은 직교 카메라의 바깥쪽은 바다 경계가 아닌 카메라 컷이다.** 두 번째 렌더에서 카메라를 올리고 프레이밍을 좁혀 화면 아래의 직선을 제거했습니다. 장면 밖 시설이나 지형을 근거 없이 늘려 화면 모서리를 덮지 않았습니다.

## 재현과 검증

Python 3 + Pillow 및 NumPy가 들어 있는 Blender 4.3 계열이 필요합니다. 공개 스냅샷과 동일한 원자료를 쓸 때 각 원본 타일의 해시를 대조할 수 있습니다.

```bash
python tooling/prepare_coast.py --cache /tmp/byobu-dem --site byobugaura
mkdir -p /tmp/byobu-ref
for x in 29201 29202 29203; do
  for y in 12898 12899 12900; do
    curl --fail -L "https://cyberjapandata.gsi.go.jp/xyz/std/15/$x/$y.png" -o "/tmp/byobu-ref/std-$x-$y.png"
    curl --fail -L "https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/15/$x/$y.jpg" -o "/tmp/byobu-ref/ort-$x-$y.jpg"
  done
done
python tooling/prepare_byobu.py /tmp/byobu-ref
blender -b --python tooling/build_coast.py -- --site byobugaura
cp docs/renders/byobugaura-strata.jpg public/assets/coast/byobugaura.jpg
npm ci
npm run verify
npm run build
```

검증은 이미지가 내장된 실제 GLB를 Three.js로 열어 두 재질의 존재, 방향·고도 변환, 렌더 대체 이미지 동일성, 3.2MB 예산, 전체 atlas와 기존 해저 지형 회귀까지 확인합니다. 브라우저를 위한 배포물에는 이 장면을 열 때만 내려받도록 연결했습니다.

## 웹 렌더 보정: 지층 표면만 과하게 어두웠던 이유

Blender에서 지층의 요철을 나타내는 색 이미지가 GLB 내보내기 과정에서 색 텍스처뿐 아니라 법선 텍스처에도 지정됐다. 갈색·회색의 픽셀은 표면 방향 벡터가 아니므로 브라우저가 그 값으로 조명을 계산하면 바위 면이 과도하게 어두워진다. 보정을 위해 광원을 일괄 밝히거나 GLB와 Blender를 교체하지 않았다. 기존 지층 재질에 한해 두 텍스처가 **동일한 이미지**를 가리킬 때만 잘못 붙은 법선 텍스처를 걷어 내고, 표고 메쉬의 표면 법선과 원래 지층 색을 그대로 쓴다.

![동일 Chromium 카메라로 캡처: 왼쪽은 잘못된 법선 적용, 오른쪽은 지층 색과 실제 메쉬 법선 사용](renders/byobugaura-webgl-normal-check.jpg)

1366×850 Chromium(WebGL2, SwiftShader)에서 같은 뷰로 비교했다. 절벽 내부의 동일한 11,996픽셀 영역은 평균 상대 휘도가 0.0091에서 0.0255로 높아졌다(sRGB 선형화 후 계산, 절대 현장 밝기가 아님). 화면 내 바다와 초지 대조 영역은 픽셀 값이 동일했다. 실제 GLB를 여는 테스트에서 색 텍스처 보존, 중복 적용 방지, 별도 정상 법선 텍스처를 건드리지 않는 경우를 확인한다.
