#include <unity.h>

#include <cstring>

#define POSEY_FIRMWARE_VERSION "native-test"
#include "api_server.h"

#include "../../src/api_responses.cpp"
#include "../../src/time_util.cpp"
#include "../../src/api_server.cpp"

WiFiClass WiFi;

bool Storage::save(const posey::Core &) { return true; }

namespace {

constexpr const char *kTestToken = "native-test-token-not-a-real-secret";

void test_authorized_get_toggles_returns_one_json_response() {
    posey::Core core;
    Storage storage;
    ProvisionConfig config;
    config.api_token = kTestToken;
    ApiServer api;
    api.begin(core, storage, config);

    WebServer &server = *WebServer::last_instance;
    const auto route = server.handlers.find({HTTP_GET, "/toggles"});
    TEST_ASSERT_TRUE(route != server.handlers.end());

    server.headers["Authorization"] = std::string("Bearer ") + kTestToken;
    route->second();

    TEST_ASSERT_EQUAL_INT(1, server.send_count);
    TEST_ASSERT_EQUAL_INT(200, server.status_code);
    TEST_ASSERT_EQUAL_STRING("application/json", server.content_type.c_str());
    TEST_ASSERT_NOT_NULL(strstr(server.response_body.c_str(), "\"toggles\":["));
    TEST_ASSERT_NOT_NULL(strstr(server.response_body.c_str(), "\"name\":\"key1\""));
    TEST_ASSERT_NOT_NULL(strstr(server.response_body.c_str(), "\"name\":\"key4\""));
    TEST_ASSERT_NOT_NULL(strstr(server.response_body.c_str(), "\"version\":0"));
}

void test_wrong_token_get_toggles_sends_one_401_without_toggle_body() {
    posey::Core core;
    Storage storage;
    ProvisionConfig config;
    config.api_token = kTestToken;
    ApiServer api;
    api.begin(core, storage, config);

    WebServer &server = *WebServer::last_instance;
    const auto route = server.handlers.find({HTTP_GET, "/toggles"});
    TEST_ASSERT_TRUE(route != server.handlers.end());

    server.headers["Authorization"] = "Bearer definitely-wrong-token";
    route->second();

    TEST_ASSERT_EQUAL_INT(1, server.send_count);
    TEST_ASSERT_EQUAL_INT(401, server.status_code);
    TEST_ASSERT_EQUAL_STRING("{\"error\":\"invalid token\"}",
                             server.response_body.c_str());
    TEST_ASSERT_NULL(strstr(server.response_body.c_str(), "\"toggles\""));
}

}  // namespace

int main(int, char **) {
    UNITY_BEGIN();
    RUN_TEST(test_authorized_get_toggles_returns_one_json_response);
    RUN_TEST(test_wrong_token_get_toggles_sends_one_401_without_toggle_body);
    return UNITY_END();
}
