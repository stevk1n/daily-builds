#include <algorithm>
#include <charconv>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <locale>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <vector>

using Int = std::int64_t;
struct Rect {
    std::string name;
    Int x, y, w, h;
};

Int parse_int(const std::string& token, Int minimum) {
    Int result = 0;
    const auto end = token.data() + token.size();
    const auto parsed = std::from_chars(token.data(), end, result);
    constexpr Int limit = 1000000000;
    if (parsed.ec != std::errc{} || parsed.ptr != end || result < minimum || result > limit) {
        throw std::runtime_error("coordinate or dimension is invalid or out of range");
    }
    return result;
}

std::vector<Rect> read_layout(std::istream& in) {
    std::vector<Rect> widgets;
    std::unordered_set<std::string> names;
    std::string line;
    std::size_t line_no = 0;
    while (std::getline(in, line)) {
        ++line_no;
        const auto first = line.find_first_not_of(" \t\r");
        if (first == std::string::npos || line[first] == '#') continue;
        try {
            std::istringstream row(line);
            row.imbue(std::locale::classic());
            std::string name, x, y, w, h, extra;
            if (!(row >> name >> x >> y >> w >> h) || (row >> extra)) {
                throw std::runtime_error("expected ID X Y WIDTH HEIGHT");
            }
            if (name.size() > 64 || name.find_first_not_of(
                "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-") != std::string::npos) {
                throw std::runtime_error("invalid widget ID");
            }
            if (widgets.size() == 1000) throw std::runtime_error("at most 1000 widgets are supported");
            if (!names.insert(name).second) throw std::runtime_error("duplicate widget ID");
            widgets.push_back({name, parse_int(x, -1000000000), parse_int(y, -1000000000),
                               parse_int(w, 1), parse_int(h, 1)});
        } catch (const std::runtime_error& error) {
            throw std::runtime_error("line " + std::to_string(line_no) + ": " + error.what());
        }
    }
    if (!in.eof() || in.bad()) throw std::runtime_error("failed to read the layout");
    return widgets;
}

void report(std::ostream& out, const std::vector<Rect>& widgets, Int width, Int height) {
    unsigned outside = 0, pairs = 0;
    for (const auto& a : widgets) {
        if (a.x < 0 || a.y < 0 || a.x + a.w > width || a.y + a.h > height) {
            ++outside;
            out << "Outside: " << a.name << '\n';
        }
    }
    for (std::size_t i = 0; i < widgets.size(); ++i) {
        const auto& a = widgets[i];
        for (std::size_t j = i + 1; j < widgets.size(); ++j) {
            const auto& b = widgets[j];
            const auto left = std::max<Int>({0, a.x, b.x});
            const auto top = std::max<Int>({0, a.y, b.y});
            const auto right = std::min({width, a.x + a.w, b.x + b.w});
            const auto bottom = std::min({height, a.y + a.h, b.y + b.h});
            if (left < right && top < bottom) {
                ++pairs;
                out << "Overlap: " << a.name << " + " << b.name << " ("
                    << (right - left) * (bottom - top) << " px^2)\n";
            }
        }
    }
    out << "Widgets: " << widgets.size() << " | Outside: " << outside
        << " | Overlap pairs: " << pairs << '\n';
}

int main(int argc, char** argv) {
    try {
        if (argc != 4) throw std::runtime_error("Usage: hud-bounds WIDTH HEIGHT LAYOUT.txt");
        const auto w = parse_int(argv[1], 1);
        const auto h = parse_int(argv[2], 1);
        std::ifstream in(argv[3]);
        if (!in) throw std::runtime_error("could not open layout file");
        const auto widgets = read_layout(in);
        report(std::cout, widgets, w, h);
        std::cout.flush();
        if (!std::cout) throw std::runtime_error("could not write report");
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
