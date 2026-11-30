#pragma once

#include <cstddef>
#include <cstdio>
#include <string>
#include <type_traits>

class String {
public:
    String() = default;
    String(const char *value) : value_(value == nullptr ? "" : value) {}
    String(const std::string &value) : value_(value) {}

    template <typename T,
              typename std::enable_if<std::is_integral<T>::value &&
                                          !std::is_same<T, char>::value,
                                      int>::type = 0>
    String(T value) : value_(std::to_string(value)) {}

    const char *c_str() const { return value_.c_str(); }
    size_t length() const { return value_.length(); }
    char operator[](size_t index) const { return value_[index]; }

    String &operator+=(const String &other) {
        value_ += other.value_;
        return *this;
    }
    String &operator+=(const char *other) {
        value_ += other;
        return *this;
    }
    String &operator+=(char other) {
        value_ += other;
        return *this;
    }

    bool operator==(const String &other) const { return value_ == other.value_; }
    bool operator==(const char *other) const { return value_ == other; }

    friend String operator+(const String &left, const String &right) {
        return String(left.value_ + right.value_);
    }
    friend String operator+(const char *left, const String &right) {
        return String(left) + right;
    }
    friend String operator+(const String &left, const char *right) {
        return left + String(right);
    }
    friend String operator+(const String &left, char right) {
        String result(left);
        result += right;
        return result;
    }

private:
    std::string value_;
};

inline unsigned long millis() { return 0; }
