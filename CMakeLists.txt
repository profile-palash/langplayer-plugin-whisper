cmake_minimum_required(VERSION 3.20)
project(langplayer-whisper-plugin VERSION 1.0.1 LANGUAGES C CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()
include(FetchContent)
# whisper.cpp, statically linked (MIT). Pinned release.
set(BUILD_SHARED_LIBS OFF CACHE BOOL "" FORCE)
set(WHISPER_BUILD_TESTS OFF CACHE BOOL "" FORCE)
set(WHISPER_BUILD_EXAMPLES OFF CACHE BOOL "" FORCE)
set(WHISPER_BUILD_SERVER OFF CACHE BOOL "" FORCE)
set(GGML_STATIC ON CACHE BOOL "" FORCE)
# Portable binary: never bake in the build machine CPU (-march=native).
set(GGML_NATIVE OFF CACHE BOOL "" FORCE)
FetchContent_Declare(whisper_cpp
  GIT_REPOSITORY https://github.com/ggml-org/whisper.cpp.git
  GIT_TAG v1.7.5
  GIT_SHALLOW TRUE)
FetchContent_MakeAvailable(whisper_cpp)
add_executable(langplayer-whisper-plugin src/main.cpp)
target_link_libraries(langplayer-whisper-plugin PRIVATE whisper)
if(CMAKE_SYSTEM_NAME STREQUAL "Linux")
  # Run on older distros: don't require the build machine's libstdc++/libgcc.
  target_link_options(langplayer-whisper-plugin PRIVATE -static-libgcc -static-libstdc++)
endif()
if(MSVC)
  target_compile_options(langplayer-whisper-plugin PRIVATE /W4)
else()
  target_compile_options(langplayer-whisper-plugin PRIVATE -Wall -Wextra)
endif()
install(TARGETS langplayer-whisper-plugin RUNTIME DESTINATION .)
install(FILES plugin.json README.md LICENSE DESTINATION .)
