# 야토미 상세 지형 경계 접합

야토미·사카도 1.8 km 상세 장면의 외곽에서, 현 전체 개관 지형과 고해상도 지형을 같은 화면 픽셀에서 교대로 보여 줄 때 낮은 시점에 어두운 틈이 드러났다. 원인을 단순히 재질로 추정하지 않고 실제 개관용 `chiba-prefecture.glb`의 `ChibaTerrain` 삼각형을 읽었다. 뷰어와 같은 위도 보정과 수직 변환 `(Y − 0.025) / 9`로 양쪽을 m 단위에서 비교했다. 아래 수치는 서로 다른 단위/해상도로 제작한 두 모델의 차이이며 현장 측량 오차가 아니다.

![야토미 동쪽 경계: 왼쪽 기존, 오른쪽 접합 처리](renders/sakura-yatomi-east-seam-before-after.jpg)

## 블렌더 메시 제작

반경 67.5 m로 모서리를 다듬은 기존 페더 윤곽으로부터 내부 거리 d를 잰다. 지역 지형의 정확한 삼각형 표고를 R, GSI 상세 표고를 H라 하면 외곽의 표시 전용 정점 표고는 `R + (H−R) · smoothstep(50m, 75m, d)` 이다. 경계에서 50 m까지 개관 높이, 50~75 m에 완만한 변화, 75 m부터는 실제 상세 입력과 정확히 동일하다. 기존 지형 셰이더나 다운로드 수는 바꾸지 않고 Blender 원본 메시와 웹 GLB에 반영했다. 도로·수로/건물은 최소 85 m 안쪽에 있으며, 접지에 사용되는 인접 10 m 격자까지 변경 범위 밖이다. GSI DEM5A 32,308점 / DEM10B 453점 원본은 `terrain`에 그대로 남고, 테두리 표시는 별도 `displayTerrain`에 둔다. 지역 GLB 및 메시 해시, 상세 원본 해시를 입력에 기록했다.

- 총 32,761 정점의 표고 중 5,536개만 외곽에서 변경, 27,225개는 그대로이다.
- 25–75% 디더가 섞이는 2,052개 정점: 평균 차이 4.8045 m → 0.0001 m 미만, 최대 23.8732 m → 0.001 m.
- 전체 페더 영역 4,796개 정점: 평균 4.7457 m → 0.7494 m. 상세 쪽이 거의 불투명해진 가장 안쪽 일부에는 차이가 남는다.
- 정점 사이 16,432개 추가 점: 진한 페더 영역에서 평균 0.0008 m, 최대 0.5687 m, 20 cm 초과 6점. 모든 시점/현장과 완벽히 같다는 뜻은 아니다.
- GLB 1,059,036 B (이전 1,086,340 B). 삼각형 83,196개, 렌더 프리미티브 6개, 면적 0인 면 0개. 도로·수로·건물 다섯 프리미티브 삼각형이 순서에 무관한 기하 체크섬(좌표 10 μm 단위)으로 동일.
- 동일 위치의 Chromium/WebGL 재현에서 동쪽의 어두운 틈이 사라졌고, 외곽의 일부 색상·표현 차이는 남는다.

![Blender Cycles: 기존 상세 렌더와 동일 카메라/조명의 접합형 메시](renders/sakura-yatomi-detail-seam.jpg)

## 다시 만들기

기존 야토미 원본 GZIP과 GLB는 [보정 전 커밋 3fccdbd](https://github.com/hslcrb/chibaken-digital-twin/tree/3fccdbdad10d9fed11fadbe16f16e0b47d907c11)에서 읽고, 저장소의 개관 GLB를 입력으로 사용한다. 아래 명령에서 `node_modules/three`가 있는 작업 디렉터리를 가정한다. Blender 빌더가 `displayTerrain`이 있으면 그것을 사용하고, 없으면 기존 `terrain`을 사용해야 한다. 따라서 다른 지형 빌드에는 변화가 없다.

```sh
THREE_ROOT=node_modules/three node tooling/audit-yatomi-seam.mjs \
  public/assets/chiba-prefecture.glb /tmp/yatomi-original.json.gz /tmp/yatomi-audit.json
python tooling/bake-yatomi-seam.py /tmp/yatomi-original.json.gz /tmp/yatomi-audit.json /tmp/sakura-yatomi.json
CHIBA_OSM_OUTPUT=/tmp blender -b --python-exit-code 1 -P tooling/build_osm_scene.py -- /tmp/sakura-yatomi.json
gltfpack -i /tmp/sakura-yatomi.glb -o /tmp/sakura-yatomi-packed.glb -kn -ke -c -noq
THREE_ROOT=node_modules/three node tooling/verify-yatomi-seam.mjs \
  /tmp/yatomi-original.glb /tmp/sakura-yatomi-packed.glb
```

개관 지형의 위치나 틀(삼각형)이 바뀔 때 다시 비교하고 접합을 내보낸다. 원본 10 m 격자 내부의 GSI 고도와 필지/도로 출처 범위는 이전 상세 지형 문서 그대로이다.
