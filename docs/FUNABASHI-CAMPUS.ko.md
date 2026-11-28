# 후나바시의 치바니혼대학제일 두 학교

[아틀라스 상세 경로](https://twin.chibaken.rhee.life/?view=funabashi-campus) (웹 배포 후) · [Blender 원본](../blender/campus/funabashi-campus.blend) · [GLB](../public/assets/campus/funabashi-campus.glb) · [모델 입력과 출처 SHA-256](../blender/campus/funabashi-campus.json)

![두 학교 외관과 주변 표고의 Blender 조감](renders/funabashi-ground.jpg)

| 초등학교 | 중·고교 건물 |
| --- | --- |
| [千葉日本大学第一小学校](https://www.nichidai-sho.ed.jp/information/access/) | [千葉日本大学第一中学・高等学校](https://www.chibanichi.ed.jp/information/access/) |
| ![초등학교 외관](renders/funabashi-primary.jpg) | ![중·고교 외관](renders/funabashi-middle.jpg) |

## 어떤 자료를 반영했습니까?

- 두 학교의 정식 이름과 별도 주소는 [후나바시시의 학교 목록](https://www.city.funabashi.lg.jp/kodomo/keikaku/001/p048436_d/fil/R8kyouikuyourann.pdf)과 각 학교 공식 페이지에서 대조했습니다. 사쿠라시 프로젝트의 다른 장면과 혼동하지 않도록 실제 후나바시 위치에 별도 상세 레이어를 만들었습니다.
- [일본대학의 초등학교 개축 소개](https://www.nihon-u.ac.jp/feature/article/1848.html)의 외관 사진에서 3단 창 배열, 모서리의 유리블록과 크림·황토 계열 벽체를 확인했습니다. [중·고교 외관 소개](https://www.chibanichi.ed.jp/facility/facility01/)에서는 넓은 수평 창띠와 콘크리트·밝은 패널의 구분을 확인했습니다. 학교 쪽 사진은 형태 참고용으로만 쓰고 재배포하지 않습니다.
- 地理院タイル（標高タイル）・国土地理院ベクトルタイル提供実験データを加工して作成. [GSI 벡터 타일](https://maps.gsi.go.jp/development/vt.html)과 [국토지리원 표고 타일](https://maps.gsi.go.jp/development/demtile.html)을 가공했습니다. [이용 규약](https://www.gsi.go.jp/kikakuchousei/kikakuchousei40182.html). 학교 윤곽을 판독할 때 공공 항공 레이어와 대조했으며, 원본 PBF/PNG·항공 이미지는 포함하지 않습니다. 수집일은 2026-11-28입니다.
- 범위는 520×520m 지형과 선택한 두 외관입니다. GSI 지형을 5m 간격의 105×105 표본으로 읽었고 범위 내 표고는 20.65–31.43m입니다. 채택한 지도 윤곽 면적은 중·고교 5,283㎡와 초등학교 1,158㎡입니다(층별 면적이나 학교 부지 전체가 아님). 도로 32개 조각은 주변 맥락이며 도로 폭은 GSI 등급에서 근사했습니다.

이 자산은 외관을 재구성한 첫 판입니다. 실제 교사 벽체 두께·층고, 창의 정확한 모듈·개수와 옥상 설비는 실측하지 않았습니다. 학교 사진에서 확인되는 연결 통로와 원형 개구부는 아직 개별 상세화하지 않았습니다. 실내, 교내 이동 동선, 출입 통제, 사람 및 학생 활동은 넣지 않았습니다. 렌더는 학교가 아니라 이 프로젝트의 시각화입니다.

## 제작 및 검증

```sh
# Python 3.12 + Pillow + Shapely 2.2 + mapbox-vector-tile 2.2
python tooling/prepare_funabashi_campus.py
blender -b -t 6 -P tooling/build_funabashi_campus.py
npm ci
npm run build
npm run verify
```

원본 관리를 위해 지도 데이터 준비와 Blender를 나눴습니다. GSI 측정 표고를 삼각형 지면으로 만들고, 동일 지면에서 외벽 아래 기준점을 구합니다. 구멍이 있는 큰 학교 윤곽은 제약 델로네 분할로 지붕 삼각형을 생성하고 윤곽 면적과 합계가 일치하는지 확인합니다. 창띠·유리블록은 메시 원형 2개를 링크해 배치하고, Blender의 GLB 내보내기에서 `EXT_mesh_gpu_instancing`으로 저장합니다. 지붕과 벽이 카메라 충돌을 책임지며 장식용 창 인스턴스는 충돌 계산에서 제외합니다. 캐시에서 레이어가 빠지면 공유 지오메트리는 한 번만 정리하고 인스턴스 버퍼도 해제합니다.

| 동일 장면 A/B | 인스턴싱 끔 | 인스턴싱 켬 |
| --- | ---: | ---: |
| GLB 바이트 수 | 864,548 | 766,764 |
| 같은 장면의 전개 삼각형 수 | 71,910 | 71,910 |
| GLB 렌더 프리미티브 제출 수 | 1,143 | 15 |
| 뷰어 실측 WebGL 호출/프레임 (1280·390px) | 1,148 | 20 (일반 14 + 인스턴스 6) |

두 GLB는 같은 Blender 메시로 내보냈습니다. 로컬 Chromium/SwiftShader에서 동일 카메라·해상도 스냅샷을 비교했으며, RGB 채널 차이가 3/255를 넘는 픽셀의 비율은 두 크기 모두 0.001% 미만이었습니다. 최초 지도 진입 시 학교 GLB는 요청하지 않고, 상세 선택 1회 이후 리셋/뒤로가기에도 재요청하지 않는 것을 확인했습니다. 이 비교는 draw call과 외형 검증이며 실기기 FPS, 열·배터리, LCP 결과는 아닙니다.
