# 가타카이 중앙해안 · Blender 제작 기록

[웹에서 보기](https://twin.chibaken.rhee.life/coast.html?site=katakai) · [Blender 원본](../blender/coast/katakai.blend) · [좌표·표고·출처 스냅샷](../blender/coast/katakai-terrain.json)

치바현의 태평양 쪽 구주쿠리 해안은 곶이나 항만과 달리, 폭이 넓은 모래톱이 완만하게 바다로 넘어갑니다. 가타카이 중앙해안에서 이 특징을 별도로 볼 수 있도록 했습니다. 1.44km 정방형의 DEM 연구 구역을 중심으로 해안선, 파랑대, 모래밭, 해안 접근로와 방풍림의 인상을 한 장면에 담았습니다. 이 프로젝트는 비공식 시각 연구이며 해양·토목 측량 자료나 항해·안전 안내가 아닙니다.

## 렌더 스틸

| 태평양 쪽에서 본 물가 | 구주쿠리 해안 조감 |
| --- | --- |
| ![가타카이의 물가와 파랑대](renders/katakai-surf.jpg) | ![해변과 외해, 방파제 조감](renders/katakai-overview.jpg) |

두 컷은 실제로 배포할 장면의 Blender 렌더입니다. Blender에서는 절차적 노멀을 조금 더해 모래와 물의 잔결을 표현합니다. 웹 뷰어는 텍스처 다운로드를 늘리지 않도록 같은 모델의 기하·정점색을 사용하므로 조명과 미세 요철의 인상은 다를 수 있습니다.

## 자료와 구현 경계

| 구분 | 모델에 반영한 부분 | 그대로 읽으면 안 되는 부분 |
| --- | --- | --- |
| [일본 국토지리원 수치표고 타일](https://maps.gsi.go.jp/development/demtile.html) | 121×121, 12m 격자. DEM5A 10,087개와 DEM10B 보완 322개. | 표고가 없는 4,232개 셀은 데이터의 null 그대로 남겼다. null은 곧 해저 표고가 아니다. |
| [국토지리원 표준지도·최신사진(심리스)](https://maps.gsi.go.jp/development/ichiran.html) | 모래밭·바다 경계를 지도에서 추적하고 정사사진으로 형태를 대조. 지도와 정사사진 각각 4개 입력 타일의 URL·SHA-256 기록. | 경계 20개 점은 화면에서 수작업 추적한 위치다. 현재 조위의 물가가 아니며 해안선 측량 성과가 아니다. 원본 지도·사진 픽셀을 텍스처로 싣지 않았다. |
| [구주쿠리마치 관광협회 가타카이 사진](https://99kankou.com/spot/212/) · [구주쿠리 라이프세이빙클럽](https://www.kujukuri.org/beach/kujukuri/katakai.html) | 넓은 모래사장 규모, 모래의 건습 대비, 개방된 파랑대의 방향, 뒷편 녹지·접근로 형태 확인. | 공식 사진 링크는 자료 확인용이다. 촬영 시점의 방문시설, 주차구획, 식생 개체나 파도를 같은 순간으로 복각하지는 않았다. |
| 별도 3D 연출 | 방파제 방향과 꺾이는 지점은 정사사진에 대조, 바다 색·끊긴 백파·모래 음영·나무는 Blender에서 생성. | 방파제 폭·높이·블록 치수, 수목 위치와 종류, 실제 부지 경계, 조고·파고·수심은 추정 표현 또는 범위 밖이다. |

## 시행착오와 수정

위쪽 영상에서 읽히는 모래와 바다 경계는 DEM의 가장 바깥 유효 셀과 바로 이어지지 않았습니다. 첫 컷에서는 그 간격을 전부 물로 채워 모래밭이 지도보다 눈에 띄게 좁아 보였고, 격자 모서리가 톱니처럼 나타났습니다. 두 입력의 경계가 같은 순간의 측량선이라는 근거는 없으므로, 표고 수치를 덮어쓰지 않았습니다. 대신 육지 쪽 유효 표본을 연결점으로 삼아, 지도에서 추적한 선까지 경사가 완만해지는 독립 모래톱 메시를 넣었습니다. 원래 표고와 복원부는 Blender의 다른 오브젝트에 남겼으며 GLB에도 그 구분을 메타데이터로 넣었습니다.

두 번째 컷에서는 큰 화면에 거의 끊김 없이 평행한 백파가 떠서 인공적인 무늬처럼 읽혔습니다. 물결마다 폭, 밝기, 굴곡을 다르게 하고 방파제 앞에서는 줄였습니다. 낮은 카메라에서 화면 아래 직선은 얕은 바다 경계가 아니라 직교 카메라의 전면에서 생기는 컷이었습니다. 시점을 올리고 서핑 구역 프레이밍을 다시 잡았습니다. 실제 조석·파랑 모델은 이 정적 작업 범위에 추가하지 않았습니다.

기존 등대·전망탑·포트타워는 치수 검증을 계속 사용합니다. 해변은 높이를 가진 구조물이 아니어서, 별도 버튼과 해안 설명을 두고 잘못된 건물 높이를 보여주지 않습니다. WebGL이 실패하면 동일 장면의 Blender 스틸을 제공합니다. 새 GLB는 해변을 열 때만 요청합니다. 기존 4개 GLB, 전역 지도 GLB나 도심 GLB를 다시 내보내지 않았습니다.

## 재현

Pillow가 있는 Python과 Blender 4.3 계열이 필요합니다. 작업 폴더의 지도·사진 원본은 공개 산출물에 넣지 않습니다. 출처가 업데이트된 경우 스냅샷의 SHA-256과 일치하지 않을 수 있으므로 새 원본으로 만든 모델을 과거에 내려받았던 결과로 표시하지 않습니다.

```bash
python tooling/prepare_coast.py --cache /tmp/katakai-dem --site katakai
mkdir -p /tmp/katakai-ort
for x in 14583 14584; do
  for y in 6459 6460; do
    curl --fail -L "https://cyberjapandata.gsi.go.jp/xyz/std/14/$x/$y.png" -o "/tmp/katakai-ort/std-$x-$y.png"
    curl --fail -L "https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/14/$x/$y.jpg" -o "/tmp/katakai-ort/ort-$x-$y.jpg"
  done
done
python tooling/prepare_katakai.py /tmp/katakai-ort
blender -b --python tooling/build_coast.py -- --site katakai
cp docs/renders/katakai-surf.jpg public/assets/coast/katakai.jpg
npm ci
npm run verify
npm run build
```

회귀 테스트는 기존 장면을 그대로 검사하고, 가타카이에서는 지도·사진의 URL과 해시, 실측점·null의 수, 해안선 추적점 순서, GLB의 높이 좌표를 원래 DEM 격자에 다시 대조합니다. GLB 파일 크기 예산은 2.2MB입니다.
