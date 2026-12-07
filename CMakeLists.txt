cmake_minimum_required(VERSION 3.20)
project(Pandamizu VERSION 1.0 LANGUAGES CXX)

set(CMAKE_CXX_EXTENSIONS OFF)
find_package(Threads REQUIRED)
include(CTest)
set(PANDAMIZU_SANITIZER "" CACHE STRING "Clang/GCC sanitizer list")

add_library(pandamizu_core src/position.cpp src/search.cpp)
target_include_directories(pandamizu_core PUBLIC src)
target_compile_features(pandamizu_core PUBLIC cxx_std_20)
target_link_libraries(pandamizu_core PUBLIC Threads::Threads)
if(CMAKE_CXX_COMPILER_ID MATCHES "Clang|GNU")
    target_compile_options(pandamizu_core PUBLIC -Wall -Wextra -Wpedantic)
endif()
if(PANDAMIZU_SANITIZER)
    target_compile_options(pandamizu_core PUBLIC
        -fsanitize=${PANDAMIZU_SANITIZER} -fno-omit-frame-pointer
        -fno-sanitize-recover=all)
    target_link_options(pandamizu_core PUBLIC -fsanitize=${PANDAMIZU_SANITIZER})
endif()

add_executable(pandamizu src/uci.cpp)
target_compile_definitions(pandamizu PRIVATE PANDAMIZU_VERSION="${PROJECT_VERSION}-rc1")
target_link_libraries(pandamizu PRIVATE pandamizu_core)
install(TARGETS pandamizu RUNTIME DESTINATION bin)

if(BUILD_TESTING)
    add_executable(core_tests tests/core.cpp)
    target_link_libraries(core_tests PRIVATE pandamizu_core)
    add_test(NAME core COMMAND core_tests)
endif()
