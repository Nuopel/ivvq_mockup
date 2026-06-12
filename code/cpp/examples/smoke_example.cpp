#include <iostream>

#include "ivvq_sonar/ivvq_sonar.hpp"

int main() {
    const ivvq_sonar::Signal input{0.0, 2.0, -4.0, 1.0};
    const ivvq_sonar::Signal normalized = ivvq_sonar::normalize_signal(input);

    std::cout << "ivvq_sonar build anchor: " << ivvq_sonar::build_config_anchor() << '\n';
    std::cout << "normalized peak: " << normalized[2] << '\n';
    return 0;
}
