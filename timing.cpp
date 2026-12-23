#include <cstdint>
// Estimate a sample interval after a measured local inference, with 25% headroom.
extern "C" std::uint32_t sample_delay(std::uint32_t ms) {
    if (ms > 96000u) return 120000u;
    const auto result = ms + ms/4u;
    return result < 2000u ? 2000u : result;
}
