#pragma once
// OpenD2K 0.0.7 예시 영상의 원본 프레임을 유지한다.
#include "platform/ui.hpp"
#include "platform/option_clips.hpp"
#include <algorithm>
#include <array>
#include <cmath>
#include <string_view>

namespace d2k::platform::ko {
struct Demo {
    std::string_view key;
    int frames, columns, labelWidth, states;
    std::array<const char*, 4> labels;
};
inline constexpr Demo demos[] = {
    {"aerial-haze", 24, 4, 47, 2, {"끄기", "켜기"}},
    {"ambient-occlusion", 24, 4, 47, 2, {"끄기", "켜기"}},
    {"anti-aliasing", 24, 4, 50, 2, {"끄기", "4배"}},
    {"art", 36, 5, 98, 3, {"원작", "확대 보정", "그래픽 팩"}},
    {"building-placement", 60, 7, 107, 3, {"솟아오름", "공중 투하", "조립"}},
    {"classic-view", 24, 4, 107, 2, {"개선형", "1998년 원작"}},
    {"display-adjust", 48, 6, 118, 4, {"기본", "밝기", "대비", "채도"}},
    {"effects-intensity", 52, 6, 109, 2, {"간결하게", "영화처럼"}},
    {"effects", 52, 6, 90, 2, {"클래식", "현대식"}},
    {"factory-queues", 24, 4, 132, 2, {"공유", "독립"}},
    {"graphics-mode", 36, 5, 104, 3, {"원작", "개선형", "3D"}},
    {"ground-detail", 24, 4, 77, 2, {"끄기", "빽빽하게"}},
    {"ground-dust", 52, 6, 47, 2, {"끄기", "켜기"}},
    {"health-bars", 36, 5, 97, 2, {"선택 시", "항상"}},
    {"hud-size", 24, 4, 84, 2, {"아주 작게", "보통"}},
    {"infantry-3d", 48, 6, 84, 2, {"3D 모델", "2D 이미지"}},
    {"infantry-size", 48, 6, 85, 2, {"기본", "1.5배"}},
    {"lighting", 24, 4, 90, 2, {"클래식", "현대식"}},
    {"minimap-look", 24, 4, 94, 2, {"원작", "상세"}},
    {"models-3d", 24, 4, 95, 2, {"그래픽 팩", "PS1"}},
    {"panel-transparency", 24, 4, 92, 2, {"끄기", "보통"}},
    {"photo-terrain", 24, 4, 47, 2, {"끄기", "켜기"}},
    {"producer-shortcuts", 36, 5, 138, 3, {"끄기", "레이더 아래", "자금 표시 아래"}},
    {"production-menu", 32, 5, 184, 4, {"끄기", "자동(독립)", "자동(공유)", "켜기(공유)"}},
    {"realistic-grade", 24, 4, 94, 2, {"선명하게", "사실적으로"}},
    {"reimagined", 24, 4, 47, 2, {"끄기", "켜기"}},
    {"shroud-edge", 24, 4, 85, 2, {"클래식", "부드럽게"}},
    {"shroud-look", 52, 6, 114, 2, {"검은색", "모래 폭풍"}},
    {"sidebar-layout", 48, 6, 123, 4, {"전체", "간소화", "두 열", "전장 명령"}},
    {"smooth-driving", 52, 6, 47, 2, {"끄기", "켜기"}},
    {"smooth-unit-motion", 60, 7, 47, 2, {"끄기", "켜기"}},
    {"sun-shadows", 24, 4, 47, 2, {"끄기", "켜기"}},
    {"terrain-3d", 24, 4, 103, 2, {"원작 타일", "새 지형"}},
    {"terrain", 36, 5, 105, 3, {"원작", "확대 보정", "새 지형"}},
    {"time-of-day", 48, 6, 76, 4, {"낮", "새벽", "해 질 녘", "밤"}},
    {"ui-scale", 24, 4, 69, 2, {"100%", "150%"}},
    {"unit-movement", 52, 6, 94, 2, {"원작", "현대식"}},
    {"vehicle-animation", 52, 6, 94, 2, {"원작", "현대식"}},
    {"vehicle-wrecks", 52, 6, 47, 2, {"끄기", "켜기"}},
    {"world-beyond-map", 24, 4, 47, 2, {"끄기", "켜기"}},
};

// 실제 재생 프레임의 좌표를 사용해 전환 시점과 자막을 일치시킨다.
inline void caption(Ui& ui, std::string_view key, const OptionClipFrame& image, SDL_FRect dst) {
    if (!SDL_getenv("D2K_REVIEW_KO") || image.src.w != 360 || image.src.h != 225) return;
    const float sx = dst.w / 360, sy = dst.h / 225;
    const auto tag = [&](std::string label, float x, float y, float w, float h, float size) {
        SDL_FRect box{dst.x+x*sx, dst.y+y*sy, w*sx, h*sy};
        ui.fill(box, {36, 24, 14, 255});
        float scale = size * sy / ui.textHeight(1.f);
        scale *= std::min(1.f, (box.w-4.f) / std::max(1.f, ui.textWidth(label,scale)));
        ui.text(label, box.x + box.w*.5f, box.y + (box.h-ui.textHeight(scale))*.5f,
                {255, 225, 168, 255}, scale, Align::Centre, false);
    };
    const int col = int(image.src.x / 360), row = int(image.src.y / 225);
    if (key == "frame-time") {
        // 수치는 이 영상의 예시이며 현재 기기의 성능이 아니다.
        static constexpr const char* times[] = {
            "120 FPS   8.4 ms", "116 FPS   8.6 ms", "112 FPS   8.9 ms", "109 FPS   9.2 ms",
            "107 FPS   9.4 ms", "104 FPS   9.6 ms", "102 FPS   9.8 ms", "100 FPS   10.0 ms",
            "97 FPS   10.3 ms", "95 FPS   10.5 ms", "92 FPS   10.8 ms", "90 FPS   11.1 ms",
            "89 FPS   11.2 ms", "90 FPS   11.2 ms", "90 FPS   11.2 ms", "88 FPS   11.3 ms"
        };
        if (col < 4 && row < 4) tag(std::string("성능 표시 예시    ") + times[row*4+col], 1, 1, 358, 24, 18);
        return;
    }
    for (const auto& demo : demos) {
        if (demo.key != key) continue;
        const int index = row*demo.columns + col;
        if (index >= demo.frames) return;
        const int step = index * demo.states / demo.frames;
        const bool bottom = key == "minimap-look" || key == "producer-shortcuts";
        std::string label = demo.labels[step];
        if (key == "smooth-unit-motion") label = "부드러운 유닛 이동 · " + label;
        float w = std::max(float(demo.labelWidth), 12.f + ui.textWidth(label, 20.f / ui.textHeight(1.f)));
        tag(label, 4, bottom ? 192 : 4, w, 29, 21);
        return;
    }
}
} // namespace d2k::platform::ko
