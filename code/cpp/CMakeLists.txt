cmake_minimum_required(VERSION 3.20)

project(ivvq_sonar_cpp LANGUAGES CXX)

include(CTest)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

option(IVVQ_SONAR_BUILD_EXAMPLES "Build IVVQ sonar example executables" ON)
option(IVVQ_SONAR_BUILD_TESTS "Build IVVQ sonar test executables" ON)

add_library(ivvq_sonar
    src/ivvq_sonar.cpp
    src/signal_parameters.cpp
    src/chirp.cpp
    src/geometry.cpp
    src/propagation.cpp
    src/processing.cpp
    src/signal_utils.cpp
)

target_include_directories(ivvq_sonar
    PUBLIC
        ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_compile_options(ivvq_sonar
    PRIVATE
        $<$<CXX_COMPILER_ID:GNU,Clang>:-Wall;-Wextra;-Wpedantic>
)

if(IVVQ_SONAR_BUILD_EXAMPLES)
    add_executable(ivvq_sonar_chirp_example
        examples/chirp_example.cpp
    )
    target_link_libraries(ivvq_sonar_chirp_example PRIVATE ivvq_sonar)
    target_compile_options(ivvq_sonar_chirp_example
        PRIVATE
            $<$<CXX_COMPILER_ID:GNU,Clang>:-Wall;-Wextra;-Wpedantic>
    )

    add_executable(ivvq_sonar_smoke_example
        examples/smoke_example.cpp
    )
    target_link_libraries(ivvq_sonar_smoke_example PRIVATE ivvq_sonar)
    target_compile_options(ivvq_sonar_smoke_example
        PRIVATE
            $<$<CXX_COMPILER_ID:GNU,Clang>:-Wall;-Wextra;-Wpedantic>
    )

    add_executable(ivvq_sonar_echo_example
        examples/echo_example.cpp
    )
    target_link_libraries(ivvq_sonar_echo_example PRIVATE ivvq_sonar)
    target_compile_options(ivvq_sonar_echo_example
        PRIVATE
            $<$<CXX_COMPILER_ID:GNU,Clang>:-Wall;-Wextra;-Wpedantic>
    )

    add_executable(ivvq_sonar_range_example
        examples/range_example.cpp
    )
    target_link_libraries(ivvq_sonar_range_example PRIVATE ivvq_sonar)
    target_compile_options(ivvq_sonar_range_example
        PRIVATE
            $<$<CXX_COMPILER_ID:GNU,Clang>:-Wall;-Wextra;-Wpedantic>
    )

    add_executable(ivvq_sonar_correlation_benchmark
        examples/correlation_benchmark.cpp
    )
    target_link_libraries(ivvq_sonar_correlation_benchmark PRIVATE ivvq_sonar)
    target_compile_options(ivvq_sonar_correlation_benchmark
        PRIVATE
            $<$<CXX_COMPILER_ID:GNU,Clang>:-Wall;-Wextra;-Wpedantic>
    )
endif()

if(IVVQ_SONAR_BUILD_TESTS)
    find_package(GTest REQUIRED)

    add_executable(ivvq_sonar_chirp_test
        tests/chirp_test.cpp
    )
    target_link_libraries(ivvq_sonar_chirp_test PRIVATE ivvq_sonar GTest::gtest_main)
    target_compile_options(ivvq_sonar_chirp_test
        PRIVATE
            $<$<CXX_COMPILER_ID:GNU,Clang>:-Wall;-Wextra;-Wpedantic>
    )
    add_test(NAME ivvq_sonar_chirp_test COMMAND $<TARGET_FILE:ivvq_sonar_chirp_test>)

    add_executable(ivvq_sonar_signal_utils_test
        tests/signal_utils_test.cpp
    )
    target_link_libraries(ivvq_sonar_signal_utils_test PRIVATE ivvq_sonar GTest::gtest_main)
    target_compile_options(ivvq_sonar_signal_utils_test
        PRIVATE
            $<$<CXX_COMPILER_ID:GNU,Clang>:-Wall;-Wextra;-Wpedantic>
    )
    add_test(NAME ivvq_sonar_signal_utils_test COMMAND $<TARGET_FILE:ivvq_sonar_signal_utils_test>)

    add_executable(ivvq_sonar_smoke_test
        tests/smoke_test.cpp
    )
    target_link_libraries(ivvq_sonar_smoke_test PRIVATE ivvq_sonar GTest::gtest_main)
    target_compile_options(ivvq_sonar_smoke_test
            PRIVATE
            $<$<CXX_COMPILER_ID:GNU,Clang>:-Wall;-Wextra;-Wpedantic>
    )
    add_test(NAME ivvq_sonar_smoke_test COMMAND $<TARGET_FILE:ivvq_sonar_smoke_test>)

    add_executable(ivvq_sonar_echo_test
        tests/echo_test.cpp
    )
    target_link_libraries(ivvq_sonar_echo_test PRIVATE ivvq_sonar GTest::gtest_main)
    target_compile_options(ivvq_sonar_echo_test
        PRIVATE
            $<$<CXX_COMPILER_ID:GNU,Clang>:-Wall;-Wextra;-Wpedantic>
    )
    add_test(NAME ivvq_sonar_echo_test COMMAND $<TARGET_FILE:ivvq_sonar_echo_test>)

    add_executable(ivvq_sonar_processing_test
        tests/processing_test.cpp
    )
    target_link_libraries(ivvq_sonar_processing_test PRIVATE ivvq_sonar GTest::gtest_main)
    target_compile_options(ivvq_sonar_processing_test
        PRIVATE
            $<$<CXX_COMPILER_ID:GNU,Clang>:-Wall;-Wextra;-Wpedantic>
    )
    add_test(NAME ivvq_sonar_processing_test COMMAND $<TARGET_FILE:ivvq_sonar_processing_test>)

    add_executable(ivvq_sonar_correlation_backend_test
        tests/correlation_backend_test.cpp
    )
    target_link_libraries(ivvq_sonar_correlation_backend_test PRIVATE ivvq_sonar GTest::gtest_main)
    target_compile_options(ivvq_sonar_correlation_backend_test
        PRIVATE
            $<$<CXX_COMPILER_ID:GNU,Clang>:-Wall;-Wextra;-Wpedantic>
    )
    add_test(NAME ivvq_sonar_correlation_backend_test COMMAND $<TARGET_FILE:ivvq_sonar_correlation_backend_test>)

    add_custom_target(check
        COMMAND ${CMAKE_CTEST_COMMAND} --test-dir ${CMAKE_BINARY_DIR} --output-on-failure
        WORKING_DIRECTORY ${CMAKE_BINARY_DIR}
        USES_TERMINAL
        COMMENT "Run the full IVVQ C++ test suite"
    )
    add_dependencies(check
        ivvq_sonar_chirp_test
        ivvq_sonar_signal_utils_test
        ivvq_sonar_smoke_test
        ivvq_sonar_echo_test
        ivvq_sonar_processing_test
        ivvq_sonar_correlation_backend_test
    )
endif()
