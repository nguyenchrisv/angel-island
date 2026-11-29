#pragma once

#include <functional>
#include <map>
#include <string>
#include <vector>

#include "Arduino.h"

enum HTTPMethod { HTTP_GET, HTTP_POST };

class WebServer {
public:
    using Handler = std::function<void()>;

    explicit WebServer(int) { last_instance = this; }

    void on(const String &uri, HTTPMethod method, Handler handler) {
        handlers[{method, uri.c_str()}] = std::move(handler);
    }
    void onNotFound(Handler handler) { not_found_handler = std::move(handler); }
    void collectHeaders(const char **, size_t) {}
    void begin() {}
    void handleClient() {}

    String header(const char *name) const {
        const auto found = headers.find(name);
        return found == headers.end() ? String() : String(found->second);
    }
    String arg(const char *name) const {
        const auto found = args.find(name);
        return found == args.end() ? String() : String(found->second);
    }
    String pathArg(int index) const {
        return index >= 0 && static_cast<size_t>(index) < path_args.size()
                   ? String(path_args[static_cast<size_t>(index)])
                   : String();
    }
    String uri() const { return String(request_uri); }

    void send(int code, const String &type, const String &body) {
        ++send_count;
        status_code = code;
        content_type = type.c_str();
        response_body = body.c_str();
    }

    std::map<std::pair<HTTPMethod, std::string>, Handler> handlers;
    Handler not_found_handler;
    std::map<std::string, std::string> headers;
    std::map<std::string, std::string> args;
    std::vector<std::string> path_args;
    std::string request_uri;
    int send_count{0};
    int status_code{0};
    std::string content_type;
    std::string response_body;

    inline static WebServer *last_instance{nullptr};
};
