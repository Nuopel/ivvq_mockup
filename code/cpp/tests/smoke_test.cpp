#include <gtest/gtest.h>

#include "ivvq_sonar/ivvq_sonar.hpp"

TEST(SmokeTest, LibraryHeaderAggregatesRuntimeSymbols) {
    const ivvq_sonar::Signal normalized = ivvq_sonar::normalize_signal(ivvq_sonar::Signal{0.0, 1.0});
    EXPECT_EQ(normalized.size(), 2U);
    EXPECT_EQ(ivvq_sonar::build_config_anchor(), 0);
}
