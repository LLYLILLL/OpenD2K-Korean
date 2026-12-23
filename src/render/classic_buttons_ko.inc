// 원작 UI_ENG.R16은 문자와 배경을 한 장에 담는다. 프레임과 입력 판정은 그대로 둔다.
    if (SDL_getenv("D2K_REVIEW_KO")) {
        if (!unicode_) unicode_ = TtfFont::makeRegular(r_);
        const std::string labels[] = {tr("UPGRADE"), tr("STARPORT"), tr("Options"), "생산", "생산", tr("PURCHASE")};
        for (int i = kUpgrade; i <= kPurchase; ++i) {
            const int state = buttons_[i].state;
            if (!state) continue;
            const Tex& t = uiFrame(i * 3 + state - 1);
            if (!t.t || t.w < 6 || t.h < 6) continue;
            const int x = bx(i), y = by(i), inset = state == 2 ? 1 : 0;
            const float pulse = i == kUpgrade && state == 1 && !upgradeRunning_ ?
                std::clamp(upgradePulse, 0.f, 1.f) : 0.f;
            for (int line = 1; line < t.h - 1; ++line) {
                const int light = (180 - 68 * line / t.h - inset * 36) + int(46 * pulse);
                fill(x+1, y+line, t.w-2, 1, {Uint8(light), Uint8(light*3/4), Uint8(light/2), 255});
            }
            const auto& label = labels[i - kUpgrade];
            float h = std::min(13.f, float(t.h - 2));
            while (h > 8 && unicode_->width(label, h) > t.w - 4) --h;
            float left = x + std::floor((t.w - unicode_->width(label, h)) / 2) + inset;
            float top = y + std::floor((t.h - h) / 2) + inset;
            unicode_->draw(label, left, top, h, {20, 10, 4, 255});
        }
    }
