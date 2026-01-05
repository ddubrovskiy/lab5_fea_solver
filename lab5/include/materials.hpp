#pragma once
#include <unordered_map>
#include <string>
#include "json.hpp"
using json = nlohmann::json;

struct Materials {
    std::vector<double> k;
};

Materials parseMaterials(const json& j) {
    Materials mats;
    mats.k.push_back(j["materials"]["outer"].get<double>());
    mats.k.push_back(j["materials"]["inner"].get<double>());
    
    return mats;
}