cmake_minimum_required(VERSION 3.16)
project(limit_tape_engine CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()

find_package(ZLIB REQUIRED)

add_executable(limit_tape_dump src/backtest_core/limit_tape_dump_main.cpp)
target_include_directories(limit_tape_dump PRIVATE ${CMAKE_SOURCE_DIR}/src)
target_link_libraries(limit_tape_dump PRIVATE ZLIB::ZLIB)
