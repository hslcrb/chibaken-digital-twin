# 광역 지도에 실제 도시와 내륙 마을 이어 붙이기

[치바 도심·항만](https://twin.chibaken.rhee.life/?view=chiba-city) · [다코마치](https://twin.chibaken.rhee.life/?view=tako-town) · [오타키마치](https://twin.chibaken.rhee.life/?view=otaki-town) · [다테야마만](https://twin.chibaken.rhee.life/?view=tateyama)

이전에는 광역 장면에서 건물 확대 링크를 누를 때 완전히 다른 페이지와 카메라가 열렸다. 지금은 **광역 지도와 같은 WebGL 장면·캔버스**의 실제 지점을 확대한다. 가까워지면 해당 상세 모델만 붙이고, 전역으로 돌아가면 원래 지형·경계가 다시 나타난다. 페이지를 새로 열어도 `?view=` 주소를 공유할 수 있으며, 예전 `city.html`·`coast.html?site=…` 링크도 동일 지도에 도착한다.

| 2024 PLATEAU 도심 | 다코마치 웹 캡처 | 오타키마치 웹 캡처 |
| --- | --- | --- |
| ![같은 광역 지도에서 치바 도심을 가까이 본 WebGL 화면](renders/unified-chiba-city.jpg) | ![광역 지도에서 다코마치의 건물 윤곽과 도로를 본 WebGL 화면](renders/unified-tako-town.jpg) | ![광역 지도에서 오타키마치 하천 곡류와 도로를 본 WebGL 화면](renders/unified-otaki-town.jpg) |

| 지점 | 근거 | 들어간 건물 | 웹 GLB |
| --- | --- | ---: | ---: |
| 치바 도심·항만 | 치바시 PLATEAU CityGML 2024 세 타일, [상세 출처](CITY.ko.md) | 4,903개, LoD1 4,511·LoD2 392 | 2,586,660 B (기존 파일 그대로) |
| 다코마치 중심 | [다코마치](https://www.town.tako.chiba.jp/), 지리원 벡터 지도 + 7,569개 표고 표본 | 2,159개 지도 윤곽 | 1,578,712 B |
| 오타키마치 중심 | [오타키마치 공식 기준점](https://www.town.otaki.chiba.jp/soshiki/soumu/3/1/7/1/825.html), 지리원 벡터 지도 + 7,569개 표고 표본 | 1,047개 지도 윤곽 | 958,756 B |

다코·오타키 표본 폭은 각각 1.72km다. 건물 개수는 지리원 지도에서 읽은 외곽을 타일 경계에서 최대한 연결한 도형 수다. 구역 외부 건물은 안 보이며, 두 마을의 높이·지붕 모양·도로 폭과 물 표면은 근사다. 정확한 용도를 추정한 것이 아니다. 치바 도심은 외부 벽·지붕·높이를 CityGML에서 읽었지만, 제공된 세 타일 외부나 건물 내부는 구현하지 않았다.

## 한 지도에서 자세히 보는 방식

```mermaid
flowchart LR
 A["전역 아틀라스 · 9× 표고"] -->|"실제 위치로 줌"| B["같은 카메라·캔버스"]
 B -->|"필요한 파일만 다운로드"| C["도시·마을·해안 · 1× 높이"]
 C -->|"전역으로 축소"| A
```

- 웹의 향은 동·높이·남, 단위는 km다. 상세 GLB의 지역 기준 위도에 맞춘 X 축 보정을 적용하고, 건물 높이는 실제 단위 그대로 `m × 0.001`로 옮긴다. 광역 지형은 필요한 순간에만 높이 과장과 광역 표고 오프셋을 없애고, 상세 지형의 내부 사각 영역에서만 광역 지면을 걷는다.
- 치바 도심 로컬 수면이 광역 바다와 만나는 곳에 직각 색 경계가 보였다. 변경하지 않은 원본 GLB에서 도심의 수면 표시를 통합 뷰어에서만 제외하고 기존 도쿄만의 수면을 계속 보이게 했다. 도심과 마을 지형은 가장자리를 좁게 겹쳐 색을 섞는다. 상세 격자와 광역 지형의 표본 간격이 달라 색이나 높이가 바뀌는 경계는 여전히 보일 수 있다.
- 마을 하천을 처음 내보냈을 때 긴 삼각면이 표고의 작은 융기를 통과해 토막나 보였다. 긴 면을 더 세밀하게 나눠 지형 높이를 다시 읽어 연속성을 개선했다. 이 물은 **지도에 표시된 하천 범위**에 시각 재질을 씌운 것이다. 조위·수심·유량을 제공하지 않는다.
- 기본 페이지에서는 도심·마을·해안 상세 파일을 받지 않는다. 커서 위치와 줌에 따라 상세 모델 하나만 표시하고, 최대 세 상세 파일을 메모리에 보관한다. 연속 클릭에서는 앞 요청을 취소하고, 이미 디코딩 중인 이전 장면이 뒤늦게 도착해도 현재 선택을 덮어쓰지 않는다. 실패해도 광역 지도는 남고 같은 위치를 다시 누를 수 있다.

## 똑같이 만들기

- **出典：国土地理院「地理院地図Vector（試験公開）」「地理院タイル（標高タイル）」を加工して作成。** [제공 실험 규격](https://maps.gsi.go.jp/development/vt.html) · [표고 규격](https://maps.gsi.go.jp/development/demtile.html) · [가공 표기](https://www.gsi.go.jp/LAW/2930-meizi.html) · [이용 안내](https://www.gsi.go.jp/LAW/2930-index.html). 기반 지도 원본 타일·사진·주소·지도 라벨은 저장소에 넣지 않았다.
- 데이터 출처 URL 및 SHA-256: [다코](../blender/towns/tako-town.json), [오타키](../blender/towns/otaki-town.json). 각 JSON은 사용한 지도 윤곽과 통합시킨 메쉬 입력, 표고를 담고 있다. 일부 지도상의 접한 외곽은 하나로 합친다.
- 편집 가능한 Blender 원본: [다코](../blender/towns/tako-town.blend), [오타키](../blender/towns/otaki-town.blend). 렌더: [다코](../public/assets/towns/tako-town.jpg), [오타키](../public/assets/towns/otaki-town.jpg).
- PLATEAU 저작권: © 千葉市, Project PLATEAU, [치바시 공개 자료](https://www.city.chiba.jp/toshi/toshi/keikaku/202505plateau.html), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), 변환·가공.

```sh
# 선택: 중앙 1.72 km 구간의 가공 입력을 원천 타일에서 다시 만들기
python -m pip install mapbox-vector-tile shapely pillow
python tooling/prepare_towns.py blender/towns .source-cache/towns

# Blender 4.3.2 및 gltfpack 1.3
mkdir -p .source-cache/raw-towns
for id in tako-town otaki-town; do
  blender -b --python tooling/build_town.py -- "blender/towns/$id.json" blender/towns .source-cache/raw-towns
  gltfpack -i ".source-cache/raw-towns/$id.glb" -o "public/assets/towns/$id.glb" -cc -noq -kn -km -ke
  cp ".source-cache/raw-towns/$id.jpg" "public/assets/towns/$id.jpg"
done
npm run verify
python -m unittest discover -s test
npm run build
```

21개 Node 테스트와 11개 Python 테스트, Vite 정적 빌드가 통과했다. 별도로 Chromium 소프트웨어 WebGL에서 치바 → 다코 → 오타키 → 다테야마를 순서대로 눌렀다. 모델 도형이 보이는지, 상세 전환 시 기존 캔버스 객체가 그대로인지, 전역으로 되돌아가면 9× 표시가 돌아오는지, 예전 해안 링크가 같은 지도에 도착하는지를 확인했다. 실기기 GPU 전반을 확인한 것은 아니다.
