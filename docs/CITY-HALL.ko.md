# 치바 시청 입면 작업 일지

[같은 지도에서 치바 시청 보기](https://twin.chibaken.rhee.life/?view=city-hall) · [재편집 가능한 Blender 파일](../blender/city/chiba-centre.blend) · [입면 GLB](../public/assets/city/chiba-cityhall.glb)

## 1. 새 청사가 맞는지부터 확인

치바시 주오구 치바미나토 1-1에는 이전 청사를 찍은 사진도 남아 있다. 이를 무작정 합치지 않았다. [치바시의 2023년 2월 1일 준공 발표](https://www.city.chiba.jp/sogoseisaku/shichokoshitsu/hisho/message2302.html), [동일 날짜의 시보 1면 준공 사진](https://www.city.chiba.jp/sogoseisaku/shichokoshitsu/kohokocho/dayori22/documents/0201-01.pdf), [2025년 최종 공사 완료 공지](https://www.city.chiba.jp/zaiseikyoku/shisan/kanzai/20250430_kouzi-kanryou.html)를 순서대로 읽었다. 이 중 2023년 1월은 청사 준공, 2025년 4월은 부지 전체 조성까지 포함한 최종 공사 완료다. 현재 건물의 외관을 판단할 때 준공 전 계획 투시도보다 완공 사진을 먼저 사용했다.

자료를 교차 대조했다. [설비 공급사 TOTO의 준공 사례](https://info.jp.toto.com/com-et/jirei/2429/)의 외부 사진은 저층동의 목조 느낌 가로 띠와 파사드 안쪽 유리, 높이 차이가 나는 두 동을 보여준다. [2024년 시 자료](https://www.city.chiba.jp/sogoseisaku/shichokoshitsu/kohokocho/documents/shiminntotomonisusumerubousaitaisaku.pdf)의 청사 외경에서는 고층동 흰 처마와 어두운 수평 창을 함께 볼 수 있다. [2024년 6월 지역 보도 현장 사진](https://chiba.keizai.biz/photoflash/1902/)을 저층동의 가로 띠 재확인에 보조로 썼다. [2018년 기본 설계 공개](https://www.city.chiba.jp/zaiseikyoku/shisan/kanzai/kihonsekkei_koukai.html)는 문서 자체가 발주 도면과 달라질 수 있다고 설명하므로, 나머지 외벽이나 상세 치수의 시공 근거로 쓰지 않았다. 사진을 복제하거나 텍스처로 배포하지 않았다.

## 2. 주소를 새 상자 좌표로 바꾸지 않았다

치바시 [공개 위치 자료](https://www.city.chiba.jp/sogoseisaku/kikikanri/kikikanri/documents/r7_commonchapter.pdf)의 북위 35°36′27″, 동경 140°06′24″로 시청 부지를 좁혔다. 이 점은 주소 대표점이지 측량된 창호 원점이 아니다. 그러고 나서 이미 사용 중인 치바시 PLATEAU 2024 Blender 원본에서 정점과 삼각형 집합을 직접 확인했다. 고층과 계단형 저층동이 연결된 LoD2 외벽 그룹은 193개 삼각형이었다. 시청 좌표계에서 동서 X -76.79~75.93m, 남북 Y -647.86~-540.42m, 하단 2.65m, 주요 파라펫 53.33m였다. 이 수치는 도심 원점의 로컬 평면 근사 좌표이고 국제 측지 사용 목적에 맞춘 것은 아니다. 4,903개 건물 전체와 집합 출처·체크섬·CC BY 4.0 표기는 [치바 도심 provenance](city-provenance.json)에 있다.

사진으로 재질을 확인할 수 있는 남서·남동 벽만 따로 적용했다. 원본 외벽의 연결성 확인 뒤 남서 64개와 남동 67개 후보를 골랐다. 이 수는 각 방향으로 향하는 PLATEAU 벽 삼각형 수이지 유리 개수나 층수는 아니다. 현장 사진에서 확인한 고층동 흰 수평 띠와 저층동의 갈색 루버를 색만 칠한 비스듬한 사각판 대신 기존 벽의 국소 평면에 붙였다.

## 3. 한 면씩 생성하고 두 각도를 검사

각 벽의 법선에서 벽을 따라가는 가로축을 계산하고, 삼각형을 가로축과 고도 기준 2차원으로 펼쳤다. 창호·루버·흰 띠 후보를 사각영역으로 만들고 삼각형 안쪽만 교차시켜 계단형 끝, 기단, 모서리 밖으로 튀어나오는 패턴을 막았다. 유리·흰 띠·가로 루버·어두운 세로틀을 각 면에서 1개씩 묶어 총 8개 메시로 유지했다. 각각 같은 위치에 완전한 새 건물을 얹는 대신 기존 CityGML 표면을 받침으로 사용했다.

확인된 것은 외부의 색, 층별 수평 띠와 유리 리듬, 저층 루버가 있는 모습이다. 시공 창호표를 얻지 못했으므로 2.4m 창틀 반복, 4.18/4.36m 작업용 층간 리듬, 유리와 부재의 두께·돌출은 모델용 근사다. 저층 루버의 최대 돌출은 0.26m로 설정했다. 유리가 어둡게 보이는 것은 입면 재질 표현이며, 실내를 볼 수 있는 창과 실내 동선은 구현하지 않았다. 사진 방향은 공개 지리와 건물 형상을 비교해 남서·남동으로 고른 것이지 사진의 촬영 나침반 기록을 확보했다는 뜻이 아니다. 북측·나머지 부속 시설에는 같은 무늬를 복제하지 않았다.

![남서 기준 카메라, 기존 회색 PLATEAU 외벽](renders/cityhall-southwest-before.jpg)

![같은 카메라의 남서 개선 결과: 흰 가로 띠와 어두운 유리](renders/cityhall-southwest-after.jpg)

![다른 남동 각도: 낮은 동의 따뜻한 가로 루버와 건물 높이의 차이](renders/cityhall-southeast-after.jpg)

## 4. 한 장면의 시청 초점과 원본 보존

웹에는 시청을 완전히 별도 장면으로 분리하지 않았다. 새 초점 주소는 기존 치바 도심과 같은 데이터를 참조하고, GLB를 다시 내려받지 않고 카메라만 시청 좌표로 이동한다. 시청을 직접 선택하거나 치바시 도심 안에서 초점/카메라가 약 290m 안으로 들어와야 보강 GLB가 추가된다. 첫 화면과 기본 치바 도심 화면에서 보강 파일을 청구하지 않으며, 보강 요청이 실패하면 기존 LoD2 건물은 그대로다. 자유 카메라와 건물 충돌은 원본 지형·벽을 유지한다. 이번에 추가한 파사드만 별도의 새 건물 충돌체로 중복 등록하지 않았다.

Blender가 1,091,400바이트 GLB를 생성한 뒤 gltfpack 1.3.0의 Meshopt로 488,372바이트로 줄였다(-55.3%). 노드 이름, 재질, 원본 출처 필드는 보존했고 좌표 양자화는 쓰지 않았다. 시청을 볼 때만 내려받는 애셋의 파일 크기이며 사이트 전체 LCP 수치가 아니다. Blender 원본에는 입면이 원래 도시 외곽과 함께 들어 있다.

![실제 웹 UI에서 회색 도심 맥락 안의 시청과 두 면](renders/cityhall-webgl.jpg)

## 5. 다시 만들기와 시험

Blender 4.3.2의 EEVEE로 남서 전후 한 쌍 및 남동 렌더를 만들었다. mesa 캐시 권한 경고는 있었지만 파일이 정상 저장된 것을 확인했다. 저장소에 들어가는 것은 생성한 렌더 내보내기이며 비교한 외부 사진이 아니다.

```sh
blender -b blender/city/chiba-centre.blend -t 4 --python tooling/build_cityhall.py
npm exec --yes --package=gltfpack@1.3.0 -- gltfpack \
  -i .source-cache/chiba-cityhall-raw.glb -o public/assets/city/chiba-cityhall.glb -cc -noq -kn -km -ke
PYTHONPATH=tooling python -m unittest discover -s test
npm run verify && npm run build
```

Python 15개 및 Node 26개와 프로덕션 빌드가 통과했다. 순수 Python 테스트는 실제 삼각형 가장자리에서 사각영역을 잘라내는 부분 및 반대 면 미적용을 확인한다. Three.js 테스트에서는 원점과 좌표축, 두 각도에 각각 4개 메시, 원본의 범위를 벗어나지 않는 결과를 실제 GLB에서 읽는다. 브라우저 검증은 소프트웨어 WebGL/Chromium 데스크톱·모바일 크기에서 기존 도심→시청→마을의 캔버스 유지와 단일 요청, 자유 모드 및 지도 복귀를 확인했다. 실제 스마트폰의 체감 성능을 측정한 결과는 아니다.

아직 다른 4,902개 건물과 두 마을의 개별 창호는 이 작업에서 바꾸지 않았다.

## 후속 작업

북동 고층 주벽에 한해 시청 기본설계 도면의 창호를 가설로 보강했다. 위 남서·남동 작업과 자료 근거의 수준이 다르다. [북동 중간 개발기와 전후 렌더](CHIBA-INTERIM-RESEARCH.ko.md) · [같은 지도에서 북동 보기](https://twin.chibaken.rhee.life/?view=city-hall-northeast)
