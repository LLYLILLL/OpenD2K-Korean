# OpenD2K 한국어판

OpenD2K의 메뉴, 전장 명령, 원작 임무 메시지와 추가 캠페인을 한국어로 제공합니다. Windows용 관리 도구에서 번역과 렌더러를 함께 설치하거나 이전 버전으로 복구할 수 있습니다.

[한국어판 내려받기](https://github.com/LLYLILLL/OpenD2K-Korean/releases/latest) · [렌더러 프로젝트](https://github.com/LLYLILLL/OpenD2K-Renderer) · [검증 기록](VALIDATION.md) · [공식 번역 안내](https://github.com/OpenD2K/opend2k/blob/b46ca2504b9ae0bc8c8cc1977cd97715ada5a1b2/docs/languages.md#adding-a-language-for-translators)

커뮤니티에서 제작한 Windows x64용 시험판입니다. 기준 버전은 **OpenD2K 0.0.7**과 **GruntMods 1.6.7**입니다. 일부 메뉴와 영상, 이미지에는 영문이 남아 있습니다. 게임 데이터와 그래픽 팩은 별도로 준비해야 합니다.

> **6번 업데이트**는 Vulkan에서 향신료 지형의 반복 계산을 줄이고 첫 실행에서 3D 모델을 찾는 문제를 수정합니다. 한글 자료는 5번과 동일합니다. 설치된 관리 도구에서 **업데이트**를 누르면 두 파일을 함께 받습니다.

## 이미 휴대용 폴더가 있다면

1. 게임을 종료하고 **듄 2000 관리.cmd**를 엽니다.
2. **업데이트**를 누릅니다. 로그인은 필요 없습니다. 관리자가 한글 패치와 서명에 지정된 렌더러를 내려받고 설치본을 검사합니다.
3. 검사 중 메뉴와 하코넨 첫 임무가 별도 설정으로 잠시 실행됩니다. 설치 완료가 표시되면 **게임 시작**을 누릅니다.

설치 중 오류가 나면 사용 중인 버전이 유지됩니다. **이전 버전 복구**는 마지막으로 검사한 실행 파일과 번역으로 돌아갑니다. 현재 설정과 저장 게임, 직접 만든 지도는 그대로 둡니다. 한 번만 설치한 PC에서는 아직 돌아갈 판이 없습니다.

## 처음 설치하는 경우

릴리스에서 **Dune2000-KO-Manager.zip**을 받아 쓰기 가능한 짧은 경로에 압축을 풉니다. 게임 자료를 보유한 사용자를 위한 관리 도구입니다. 기존 설치본을 보존하려면 아래 위치에 같은 버전의 사본을 준비합니다.

| 폴더 | 준비할 자료 |
| --- | --- |
| `.local/portable/OpenD2K-0.0.7-windows-x64/` | [OpenD2K Windows x64](https://github.com/OpenD2K/opend2k/releases/tag/v0.0.7)의 d2k.exe, SDL3.dll, assets, campaigns, licenses와 동봉 문서 |
| 위 폴더의 `UserData/artpacks/` | opend2k-redesign, models-reimagined, ground-clutter, photo-terrain |
| `.local/portable/GruntMods/Dune 2000 Gruntmods Edition 1.6.7/Dune 2000/data/` | [GruntMods](https://gruntmods.com/dune_2000_gruntmods_edition/)의 게임 자료. UI_DATA/Text.UIB가 이 아래에 있어야 합니다. |

**듄 2000 관리.cmd → 업데이트**로 처음 설치합니다. 기본 자료의 내용이나 파일 구성이 다르면 설치가 보류됩니다. 기존 설치 폴더를 그대로 두고 별도 사본에서 사용하십시오. [검증 기록](VALIDATION.md)에 설치 위치와 점검 방법을 정리했습니다. 

**듄 2000 AI 제작.cmd**는 로컬 지도 편집기를 Codex에 연결합니다. 이 기능에는 별도의 Codex 설치와 로그인이 필요합니다.

## 번역에 참여하기

| 대상 | 위치 |
| --- | --- |
| 메뉴와 버튼, 설정 설명 | [영문과 한국어 대응표](src/render/ui_text_ko.inc) |
| 유닛, 시설, 임무 문구 | [문자열 키와 한국어](assets/lang/ko/text_ko.tsv) |
| 용어 통일 | [용어집](assets/lang/ko/glossary.tsv) |
| 추가 임무 | [황제 9개](campaigns/emperor) · [GruntMods 19개](campaigns/gruntmods) |

원문 키와 서식 지정자, 줄바꿈 순서를 유지합니다. 원작 영어 본문과 게임 파일은 커밋하지 않습니다. 공식 기여를 계획할 때는 위 번역 안내에 따라 담당자가 겹치지 않도록 먼저 협의합니다. 이 저장소는 공식 채택 전의 독립 작업입니다.

## 개발과 배포

소스 준비와 통합 빌드는 [렌더러 빌드 안내](https://github.com/LLYLILLL/OpenD2K-Renderer#빌드)를 참고하십시오. 패치와 렌더러를 독립적으로 검토한 뒤 호환되는 조합만 배포합니다. 개별 프로젝트의 새 버전이 발표되면 해당 버전의 변경점을 검토하고 재빌드·검사해야 합니다.

관리 프로그램은 .NET Framework와 Python 3.13.17 Windows embeddable package를 사용합니다. Python은 폴더 안에 포함하며 시스템 설정을 변경하지 않습니다. 관리 창은 `tools/UpdateCenter.cs`에서 빌드합니다. 공개키는 `tools/release-public.xml`에 있습니다. 독립 배포판은 자체 키 쌍과 저장소 주소를 사용하십시오.

[OpenD2K](https://github.com/OpenD2K/opend2k) 기여자에게 감사를 전합니다. 엔진 변경 코드와 도구는 [GPL-3.0-or-later](LICENSE)를 따릅니다. 원작 및 별도 에셋은 각 권리자의 자료입니다. [에셋 안내](LICENSE-ART.md) · [추가 허가](LICENSE-EXCEPTION.md)
