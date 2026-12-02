# Math Drawing Kit Plugin

수업 자료와 시험지에 넣을 다항함수 그래프와 확률 문제용 음영 공을 그립니다. 300 dpi PNG, 편집 가능한 SVG, 다시 그릴 때 쓰는 조건 JSON을 제공합니다.

## 저장소 주소로 설치

```text
https://github.com/ray-math/math-drawing-kit-plugin
```

### Claude 웹 · 데스크톱 · Cowork

1. **Customize → Plugins → Add → Add marketplace → Add from a repository**를 엽니다.
2. 위 저장소 주소를 붙여 넣고 동기화합니다.
3. **Math Drawing Kit**를 선택해 추가합니다.

Claude 유료 플랜에서 사용할 수 있으며 조직 정책에 따라 저장소 추가가 제한될 수 있습니다. [Claude 플러그인 도움말](https://support.claude.com/en/articles/13837440-use-plugins-in-claude)

### ChatGPT 워크스페이스

1. 워크스페이스 관리자가 **Admin → Plugins → Add → Import marketplace**를 엽니다.
2. **Source**에 위 주소를 붙여 넣고 **Path**는 비워 둡니다. **Import marketplace**를 선택한 뒤 메시지가 표시되면 GitHub 접근을 승인합니다.
3. 관리자가 **Math Drawing Kit**를 설치 가능하게 설정하면 구성원이 워크스페이스 플러그인 목록에서 설치할 수 있습니다.

GitHub 주소 가져오기에는 워크스페이스 관리자 권한이 필요합니다. 개인 ChatGPT 웹에서는 디렉터리에 제공된 플러그인을 설치할 수 있습니다. [GitHub 가져오기](https://learn.chatgpt.com/docs/enterprise/plugin-management) · [ChatGPT 플러그인 설치](https://learn.chatgpt.com/docs/plugins)

### Codex CLI

```sh
codex plugin marketplace add https://github.com/ray-math/math-drawing-kit-plugin.git
codex plugin add math-drawing-kit@math-drawing-kit
```

[Codex CLI 플러그인 명령](https://learn.chatgpt.com/docs/developer-commands#codex-plugin)

### Claude Code

```sh
claude plugin install math-drawing-kit --marketplace https://github.com/ray-math/math-drawing-kit-plugin
```

## 사용 예시

설치 후 새 채팅에서 “Math Drawing Kit로 구간 [-1, 3]에서 y = (x - 1)^2 - 1의 그래프를 폭 80 mm로 그려 줘”라고 요청합니다.
