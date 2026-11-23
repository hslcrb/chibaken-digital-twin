# 치바현 여객철도 표시층 개발기

현 전체가 한눈에 들어오는 광역 지형판에 대중교통 축을 추가했다. 의정부 작업처럼 지형과 선형을 따로 확인할 수 있게 하되, 이 버전은 운행 재현이나 실제 레일·역사 모델보다 **어느 지역을 어떤 철도가 잇는가**를 먼저 보여준다.

![여객철도를 켠 상태로 Blender에서 렌더링한 치바현 상공](renders/chiba-rail-overhead.jpg)

## 출처와 적용 범위

- 일본 국토교통성 [국토수치정보 N02 철도 데이터 2025년판](https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N02-2025.html), 기준일 2025-12-31, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). 본 프로젝트가 치바현 경계로 잘랐고 시각화했다. ZIP SHA-256은 `blender/chiba-rail.json`에 보존했다.
- 도형은 N02의 철도 구간과 역 선형을 사용한다. 화물 전용선, 폐선, 실시간 운행·배차와 당일 운휴는 이 자료 범위가 아니다. 경계 밖이나 공유수면에 걸친 구간은 클리핑 뒤 잘려 보일 수 있다.
- N03 54개 시정촌을 병합한 경계로 잘라 **구간 레코드 846개, 역 선형 레코드 386개**가 남았다. 동일 역사에 여러 노선·방향 레코드가 있을 수 있으므로 이는 역 개수와 다르다. 지도에서 맞닿은 표식은 약 130m 셀로 겹침을 줄였다.
- 기존 지형은 수직 9배 표현이다. 철도 높이는 지표에 얹은 시각화 값이며 고가·터널 구조는 표현하지 않았다. 지도의 길 너비도 읽기 쉽게 과장했다.

```mermaid
flowchart LR
  A["N02 2025<br/>노선·역 선형"] --> C["OGR 교집합"]
  B["N03<br/>54개 경계 병합"] --> C
  C --> D["위경도 레코드<br/>846 구간 · 386 역 선형"]
  D --> E["Blender<br/>지형 위 철도 메시 2개"]
  E --> F["chiba-rail.glb"]
  F --> G["웹에서 여객철도를 켤 때만 로드"]
  H["기존 지형 GLB"] --> G
  classDef data fill:#dce9f4,stroke:#5175a1,color:#112c4e
  classDef process fill:#fbebce,stroke:#ae7841,color:#532e04
  classDef output fill:#daf0e4,stroke:#4f876c,color:#113b25
  class A,B,H data
  class C,D,E process
  class F,G output
```

## 구현과 재현

N02 배포본의 UTF-8 GeoJSON을 ZIP에서 읽는다. OGR의 `ST_MakeValid`로 경계를 정리하고 `ST_Union`으로 내부 시정촌선을 제거한 후 교집합을 구했다. 이후 국토수치정보의 노선명, 운행 주체, 철도 종류와 역명을 보존하되 웹은 경량 GLB만 내려받는다.

긴 세그먼트를 약 200m 이하로 나누고 기존 지형 보간 함수에 맞물리게 만들었다. 모든 선과 정류장 표시를 각각 한 메시로 결합해 수백 개를 별도 렌더링하지 않는다. 하나의 Blender 원본에는 기존 지형과 철도 컬렉션이 함께 들어간다. 웹에서는 지형 GLB를 그대로 유지하고, 처음 ‘여객철도’를 선택할 때만 철도 GLB에 접근한다. 로딩 도중 체크를 해제해도 레이어는 켜지지 않으며, 실패 시 체크 상태를 복구해서 재시도할 수 있다.

```sh
curl -fLO https://nlftp.mlit.go.jp/ksj/gml/data/N02/N02-25/N02-25_GML.zip
python tooling/prepare_rail.py N02-25_GML.zip blender/chiba-input.json blender/chiba-rail.json
blender -b --python tooling/build_blender.py
blender -b blender/chiba-prefecture.blend --python tooling/render_rail.py -- "$PWD/docs/renders/chiba-rail-overhead.jpg"
npm ci
npm run build
npm run verify
python -m unittest discover -s test
```

검증은 기존 지형 GLB에 철도 객체가 포함되지 않는지, 별도 GLB 헤더와 바이트 길이가 맞는지, 철도 메시가 정확히 2개인지, 원본 레코드 숫자와 기준 출처 및 나리타 공항 역명이 남아 있는지 확인한다. 건물 실측, 궤도 높이, 실내 보행, 운전 시뮬레이션은 이 테스트 범위가 아니다.
