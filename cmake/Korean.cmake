if(PROJECT_NAME STREQUAL "d2k" AND CMAKE_SOURCE_DIR STREQUAL CMAKE_CURRENT_SOURCE_DIR)
  function(d2k_korean_sources)
    set(ko "${CMAKE_SOURCE_DIR}/../korean")
    get_target_property(core d2k_core SOURCES)
    list(FILTER core EXCLUDE REGEX "formats/(mission_ini|community)[.]cpp$")
    set_property(TARGET d2k_core PROPERTY SOURCES ${core} "${ko}/mission_ini.cpp" "${ko}/community.cpp")
    get_target_property(front d2k_frontend SOURCES)
    list(FILTER front EXCLUDE REGEX "platform/(app|language|original_menus|catalog|game_data|data_dir|community_menu|menu_setup|ui|game_options)[.]cpp$")
    list(FILTER front EXCLUDE REGEX "(classic_sidebar|ui_text|ttf_font)[.]cpp$")
    set_property(TARGET d2k_frontend PROPERTY SOURCES ${front}
      "${ko}/ko_menu_setup.cpp" "${ko}/ko_ui.cpp" "${ko}/ko_game_options.cpp"
      "${ko}/ko_catalog.cpp" "${ko}/ko_game_data.cpp" "${ko}/ko_data_dir.cpp" "${ko}/ko_community_menu.cpp"
      "${ko}/ko_classic_sidebar.cpp" "${ko}/ko_original_menus.cpp"
      "${ko}/ui_text.cpp" "${ko}/ttf_font.cpp" "${ko}/ko_app.cpp" "${ko}/ko_language.cpp")
    set_source_files_properties("${ko}/ui_text.cpp" "${ko}/ttf_font.cpp"
      PROPERTIES INCLUDE_DIRECTORIES "${CMAKE_SOURCE_DIR}/src/render")
    set_property(SOURCE "${ko}/ui_text.cpp" APPEND PROPERTY OBJECT_DEPENDS "${ko}/ui_text_ko.inc;${ko}/notes_ko.inc")
    set_property(SOURCE "${ko}/ko_ui.cpp" "${ko}/ko_menu_setup.cpp" APPEND PROPERTY OBJECT_DEPENDS "${ko}/setup_clips.hpp")
    add_executable(d2k-ko "${CMAKE_SOURCE_DIR}/src/platform/main.cpp")
    target_link_libraries(d2k-ko PRIVATE d2k_frontend)
  endfunction()
  cmake_language(DEFER CALL d2k_korean_sources)
endif()
