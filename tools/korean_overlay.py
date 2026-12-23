"""원본 소스를 보존한 채 한국어 표시와 캠페인 번역을 빌드한다."""
import hashlib
import os
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
UPSTREAM=ROOT/'.local/upstream'
DEST=ROOT/'.local/korean'
KO=ROOT/'src/render/ui_text_ko.inc'

def unique(text, old, new):
    if text.count(old) != 1:
        raise ValueError('공식 소스의 변경 지점 확인 필요 — '+old)
    return text.replace(old,new)


def output(name,data):
    path = DEST / name
    content = data.encode('utf-8')
    if not path.exists() or path.read_bytes() != content:
        path.write_bytes(content)


def setup_sources(platform):
    output('setup_clips.hpp',(ROOT/'src/render/setup_clips.hpp').read_text('utf8'))
    for name,frame,ui,key in [('ui','clip','*this','tipClip_'),('menu_setup','image','ui_','clip')]:
        code=(platform/(name+'.cpp')).read_text('utf8')
        draw=f'SDL_RenderTexture(r_, {frame}.texture, &{frame}.src, &dst);'
        code=unique(code,draw,draw+f'\n            ko::caption({ui}, {key}, {frame}, dst);')
        output('ko_'+name+'.cpp','#include "setup_clips.hpp"\n'+code)

    opts=(platform/'game_options.cpp').read_text('utf8')
    marker='const auto selected = lang::fromCode(languageCode(s));'
    opts=unique(opts,marker,marker+'''
    static constexpr const char* namesKo[] = {
        "영어", "프랑스어", "독일어", "스페인어", "러시아어(PS1)", "러시아어(PC)",
        "러시아어(AI)", "우크라이나어", "중국어 간체", "네덜란드어"
    };
    static_assert(std::size(namesKo) == lang::kCount);
    const bool korean = SDL_getenv("D2K_LANG_ROOT") != nullptr;''')
    for kind in ('labels','opts'):
        marker=kind+'.push_back(id == lang::Id::ChineseSimplified'
        opts=unique(opts,marker,kind+'.push_back(korean ? namesKo[static_cast<int>(id)] : id == lang::Id::ChineseSimplified')
    opts=unique(opts,'a.needs.empty() ? std::string(tr("Advanced: mix text, voices, cutscenes"))',
                'a.needs.empty() ? std::string(korean ? "한국어 인터페이스 우선" : tr("Advanced: mix text, voices, cutscenes"))')
    output('ko_game_options.cpp',opts)


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    font_path = Path(os.environ['WINDIR']) / 'Fonts/malgun.ttf'
    font_hash = hashlib.sha256(font_path.read_bytes()).hexdigest() if font_path.exists() else ''
    output('ui_text_ko.inc', KO.read_text(encoding='utf-8'))
    notes = (ROOT / 'src/render/notes_ko.inc').read_text(encoding='utf-8')
    output('notes_ko.inc', notes)
    render = UPSTREAM/'src/render'
    table = (render/'ui_text.cpp').read_text('utf-8')
    table = unique(table, 'constexpr int kDutch = 7;', '''constexpr int kDutch = 7;
constexpr int kKorean = 8;
constexpr UkRow kKoreanRows[] = {
#include "ui_text_ko.inc"
#include "notes_ko.inc"
};''')
    table = unique(table, 'lang = code == "fr" ?', 'lang = code == "ko" ? kKorean : code == "fr" ?')
    table = unique(table,'if (lang == kDutch) {','''if (lang == kKorean) {
        static const TranslationTable korean = [] {
            TranslationTable map;
            for (const auto& row : kKoreanRows) map.emplace(row.en, row.uk);
            return map;
        }();
        const auto it = korean.find(english);
        return it != korean.end() ? it->second : english;
    }
    if (lang == kDutch) {''')
    table = unique(table,'lang == kDutch ? tr(h.en)', 'lang == kDutch || lang == kKorean ? tr(h.en)')
    output('ui_text.cpp','#include <cstdio>\n#include <cstdlib>\n'+table)
    platform = UPSTREAM/'src/platform'
    setup_sources(platform)
    language=(platform/'language.cpp').read_text('utf8')
    language=unique(language,'lang::setActiveCodepage(gResolved.codepage);','''if (const char* root = SDL_getenv("D2K_LANG_ROOT"); root && *root) {
        gResolved.codepage = lang::kUtf8;
        gResolved.ownTextTsv = std::string(root) + "/assets/lang/ko/text_ko.tsv";
    }
    lang::setActiveCodepage(gResolved.codepage);''')
    language=unique(language,'return lang::campaignSuffix(gResolved.sel.text);',
                    'return SDL_getenv("D2K_LANG_ROOT") ? "ko" : lang::campaignSuffix(gResolved.sel.text);')
    language=unique(language,'std::string uiTextLanguage(const Settings& settings) {',
                    'std::string uiTextLanguage(const Settings& settings) {\n    if (SDL_getenv("D2K_LANG_ROOT")) return "ko";')
    output('ko_language.cpp',language)
    # 정렬, 진행도 ID, 임무 분기를 원문으로 구성한 다음 표시용 이름과 설명만 교체한다.
    catalog=(platform/'catalog.cpp').read_text('utf8')
    marker='c.community = formats::buildCommunityCampaigns(refs, dataDir);'
    catalog=unique(catalog,marker,marker+'''
        if (const char* root = SDL_getenv("D2K_LANG_ROOT"); root && SDL_getenv("D2K_KO_MISSIONS")) {
            const std::string folder = std::string(root) + "/campaigns/gruntmods";
            for (auto& m : c.custom) {
                if (!m.builtin.empty()) continue;
                const auto loc = formats::findFileNoCase(folder, m.stem + ".ko.ini");
                if (loc.empty()) continue;
                const auto overlay = formats::loadMissionIni(loc);
                if (!overlay.name.empty()) {
                    m.name = overlay.name;
                    const auto dash=m.name.rfind(" - ");
                    m.shortName = dash==std::string::npos ? m.name : m.name.substr(dash+3);
                }
                if (!overlay.briefing.empty()) m.briefing = formats::missionBriefingUtf8(overlay);
            }
            for (auto& cc : c.community) {
                if (!cc.builtin.empty() || cc.steps.empty() || cc.steps.front().missions.empty()) continue;
                const auto& title=c.custom.at(cc.steps.front().missions.front()).name;
                const auto sep=title.find(" - 임무 ");
                if (sep != std::string::npos) cc.name = cc.series = title.substr(0,sep);
            }
        }''')
    output('ko_catalog.cpp',catalog)
    # 편집기로 직접 만든 캠페인만 별도 폴더에서 추가한다. 기존 배포판 경로는 그대로 둔다.
    directory=(platform/'data_dir.cpp').read_text('utf8')
    directory=unique(directory,'        if (root.empty()) SDL_Log("Built-in campaigns: no \'campaigns\' folder next to the program");',
        '''        if (const char* stories = SDL_getenv("D2K_KO_STORIES"); stories && fs::is_directory(stories,ec)) {
            formats::forEachDirEntry(stories, [&](const fs::directory_entry& e) {
                const auto name=e.path().filename().string();
                if (name.rfind("story_",0)==0 && e.is_directory(ec) &&
                    fs::is_regular_file(e.path()/"campaign.ini",ec)) out.push_back(e.path().string());
            });
        }
        if (root.empty()) SDL_Log("Built-in campaigns: no 'campaigns' folder next to the program");''')
    output('ko_data_dir.cpp',directory)
    labels=(platform/'community_menu.cpp').read_text('utf8')
    labels=unique(labels,'if (!c.builtin.empty()) {  // our own campaign',
        '''if (c.builtin.rfind("story_",0)==0) {
        out.push_back(translated && formats::lang::activeCodepage()==formats::lang::kUtf8 ?
            "사용자 제작 캠페인입니다. 이전 임무를 완수하면 다음 임무가 열립니다." : "User campaign");
    } else if (!c.builtin.empty()) {  // our own campaign''')
    output('ko_community_menu.cpp',labels)
    game_data=(platform/'game_data.cpp').read_text('utf8')
    game_data=unique(game_data,'        mi = formats::loadMissionIni(findFileNoCase(missionsDir, stem + ".ini"));',
        '''        const auto iniPath = findFileNoCase(missionsDir, stem + ".ini");
        mi = !useOverlay && SDL_getenv("D2K_KO_MISSIONS") && campaignTextSuffix() == "ko" ?
            formats::loadMissionIni(iniPath, "ko") : formats::loadMissionIni(iniPath);''')
    output('ko_game_data.cpp',game_data)
    ini=(UPSTREAM/'src/formats/mission_ini.cpp').read_text('utf8')
    ini=unique(ini,'const std::string loc = localizedIniPath(path, suffix);','''std::string loc = localizedIniPath(path, suffix);
    if (suffix == "ko" && loc.empty()) {
        if (const char* root = std::getenv("D2K_LANG_ROOT")) {
            const auto p = std::filesystem::path(path);
            const auto file = p.stem().string() + ".ko.ini";
            if (p.parent_path().filename() == "emperor")
                loc = findFileNoCase(std::string(root) + "/campaigns/emperor", file);
            else if (const char* missions = std::getenv("D2K_KO_MISSIONS");
                     missions && std::filesystem::equivalent(p.parent_path(), missions, ec))
                loc = findFileNoCase(std::string(root) + "/campaigns/gruntmods", file);
        }
    }''')
    output('mission_ini.cpp',unique(ini,'"zh-cn", "nl"};', '"zh-cn", "nl", "ko"};'))
    # 이름에서 임무 번호를 읽는 공식 목록에도 한국어가 있어야 황제 탭이 유지된다.
    community=(UPSTREAM/'src/formats/community.cpp').read_text('utf8')
    output('community.cpp',unique(community,'for (const char* w : {"Mission",',
                                  r'for (const char* w : {"\xEC\x9E\x84\xEB\xAC\xB4", "Mission",'))
    # 원작 목록의 빈 분기가 내부 키 이름으로 표시되지 않게 한다. 실제 지도 유무를 따른다.
    original=(platform/'original_menus.cpp').read_text('utf8')
    original=unique(original,'if (!found) ov.disabled.insert(w.name);','''if (!found) ov.disabled.insert(w.name);
                    if (SDL_getenv("D2K_LANG_ROOT") && want.size() == 8 && want[2] == 'v') {
                        if (!found) ov.text[w.name] = "-";
                        else if (!res_.hasText(w.field(0))) {
                            const char* house = want[0] == 'o' ? "오르" : want[0] == 'h' ? "하코" : "아트";
                            ov.text[w.name] = std::string(house) + " " + want[1] + "-" + want[3];
                        }
                    }''')
    output('ko_original_menus.cpp',original)
    classic=(render/'classic_sidebar.cpp').read_text('utf8')
    anchor='}\n\nvoid ClassicSidebar::draw(const game::World& w,'
    output('ko_classic_sidebar.cpp',unique(classic,anchor,
           (ROOT/'src/render/classic_buttons_ko.inc').read_text('utf8')+'\n'+anchor))
    app=(platform/'app.cpp').read_text('utf8')
    app=unique(app,'SDL_SaveBMP(s, path.c_str())','SDL_SavePNG(s, path.c_str())')
    output('ko_app.cpp',app)
    font = (render/'ttf_font.cpp').read_text('utf-8')
    font = unique(font, 'const stbtt_fontinfo* chineseFont() {', 'const stbtt_fontinfo* fallbackFont(std::uint32_t cp) {')
    font = unique(font, 'FontAsset() {','FontAsset(const std::string& path, const char* expected) {')
    font = unique(font, '            const std::string& path = chineseFontPath();\n','')
    font = unique(font, '== kChineseFontSha256)', '== expected)')
    font = unique(font, 'static const FontAsset source;', f'''if ((cp >= 0xAC00 && cp <= 0xD7A3) || (cp >= 0x3130 && cp <= 0x318F) || cp == 0x2026 || cp == 0x201C || cp == 0x201D) {{
        static const FontAsset korean(R"font({font_path.as_posix()})font", "{font_hash}");
        if (korean.ok && !SDL_getenv("D2K_KO_BUNDLED_FONT")) return &korean.font;
        static const FontAsset portable(platform::findBundledAsset("assets/fonts/ko/NanumGothic-Regular.ttf"),
                                        "76f45ef4a6bcff344c837c95a7dcc26e017e38b5846d5ae0cdcb5b86be2e2d31");
        if (!portable.ok) return nullptr;
        static const bool logged = [](){{ SDL_Log("KO font: NanumGothic"); return true; }}();
        (void)logged;
        return &portable.font;
    }}
    static const FontAsset source(chineseFontPath(), kChineseFontSha256);''')
    if font.count('chineseFont()') != 2:
        raise ValueError('글꼴 대체 경로 변경')
    output('ttf_font.cpp',font.replace('chineseFont()', 'fallbackFont(cp)'))

if __name__=='__main__':
    main()
