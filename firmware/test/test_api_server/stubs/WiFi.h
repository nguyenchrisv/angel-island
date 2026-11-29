#pragma once

#include "Arduino.h"

constexpr int WL_CONNECTED = 3;

class IPAddress {
public:
    String toString() const { return String("0.0.0.0"); }
};

class WiFiClass {
public:
    int status() const { return WL_CONNECTED; }
    IPAddress localIP() const { return IPAddress(); }
};

extern WiFiClass WiFi;
