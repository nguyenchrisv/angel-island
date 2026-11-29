#pragma once

#include "Arduino.h"

class UriBraces : public String {
public:
    explicit UriBraces(const char *uri) : String(uri) {}
};
