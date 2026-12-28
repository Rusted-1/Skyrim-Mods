# Who Are You? - SKSE plugin. GPL-3.0-or-later (see LICENSE.txt), because it links CommonLibSSE-NG.
# Build: powershell -ExecutionPolicy Bypass -File Build-Plugin.ps1
cmake_minimum_required(VERSION 3.21)
project(WhoAreYou VERSION 1.0.2 LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# CommonLibSSE-NG 19.0.0 (extern/), one DLL for Skyrim SE 1.5.97 and AE; no VR, no library tests.
set(ENABLE_SKYRIM_SE ON CACHE BOOL "" FORCE)
set(ENABLE_SKYRIM_AE ON CACHE BOOL "" FORCE)
set(ENABLE_SKYRIM_VR OFF CACHE BOOL "" FORCE)
set(BUILD_TESTS OFF CACHE BOOL "" FORCE)
set(SKSE_SUPPORT_XBYAK ON CACHE BOOL "" FORCE)
# 1.0: source-file names are compiled into the DLL (log and assert locations); cut the builder's folders off them,
# so "C:\...\Who_Are_You\Plugin\src\main.cpp" becomes "Plugin\src\main.cpp". For CommonLib too (added below).
get_filename_component(WAY_TRIM_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/.." ABSOLUTE)
file(TO_NATIVE_PATH "${WAY_TRIM_ROOT}/" WAY_TRIM_ROOT)
add_compile_options("/d1trimfile:${WAY_TRIM_ROOT}")
add_subdirectory(extern/CommonLibSSE-NG)
# The library only loads its add_commonlibsse_plugin() helper on its prebuilt path, so load it here.
include(extern/CommonLibSSE-NG/cmake/CommonLibSSE.cmake)

add_commonlibsse_plugin(${PROJECT_NAME}
    NAME "WhoAreYou"
    AUTHOR "Rusted-1"
    USE_ADDRESS_LIBRARY
    SOURCES src/main.cpp src/compat.cpp)
target_compile_features(${PROJECT_NAME} PRIVATE cxx_std_23)
# CommonLib's headers expect its PCH first, in every file (including the generated plugin-info file).
target_precompile_headers(${PROJECT_NAME} PRIVATE src/PCH.h)

# Smithing Tracer: a separate test tool (not part of Who Are You?). It only watches the improve screen and logs to
# My Games\Skyrim Special Edition\SKSE\SmithingTracer.log. Built into .\build\Release\SmithingTracer.dll.
add_commonlibsse_plugin(SmithingTracer
    NAME "SmithingTracer"
    AUTHOR "Rusted-1"
    VERSION 0.1.1
    USE_ADDRESS_LIBRARY
    SOURCES src/tracer/main.cpp)
target_compile_features(SmithingTracer PRIVATE cxx_std_23)
target_precompile_headers(SmithingTracer PRIVATE src/PCH.h)
