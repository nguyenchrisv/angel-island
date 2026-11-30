#include <unity.h>

#include "device_identity.h"

void test_device_identity_uses_angel_island_hostname() {
    TEST_ASSERT_EQUAL_STRING("angel-island", posey::identity::kHostname);
    TEST_ASSERT_EQUAL_STRING("angel-island.local", posey::identity::kMdnsHost);
}

int main(int, char **) {
    UNITY_BEGIN();
    RUN_TEST(test_device_identity_uses_angel_island_hostname);
    return UNITY_END();
}
