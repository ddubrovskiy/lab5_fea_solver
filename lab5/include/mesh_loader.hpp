#include <fstream>
#include <sstream>
#include <vector>
#include <map>
#include <string>
#include <iostream>
#include "types.hpp"

static int getNodeIndex(
    double x, double y,
    std::vector<Node>& nodes,
    std::map<std::pair<double,double>, int>& nodeMap
) {
    auto key = std::make_pair(x, y);
    auto it = nodeMap.find(key);
    if (it != nodeMap.end())
        return it->second;

    int id = nodes.size();
    nodes.push_back({x, y});
    nodeMap[key] = id;
    return id;
}

void loadMeshFromFile(
    const std::string& filename,
    std::vector<Node>& nodes,
    std::vector<Element>& elements
) {
    std::ifstream in(filename);
    if (!in)
        throw std::runtime_error("Cannot open mesh file");

    std::map<std::pair<double,double>, int> nodeMap;

    std::string line;
    std::vector<std::pair<double,double>> localCoords;

    while (std::getline(in, line)) {
        if (line.empty())
            continue;

        // Начало нового элемента
        if (line.find("Element") != std::string::npos) {
            // если что-то накопилось — закрываем предыдущий
            if (!localCoords.empty()) {
                Element e;
                for (auto& p : localCoords)
                    e.nodes.push_back(
                        getNodeIndex(p.first, p.second, nodes, nodeMap)
                    );
                elements.push_back(e);
                localCoords.clear();
            }
            continue;
        }

        // Читаем координаты
        std::istringstream iss(line);
        double x, y;
        if (!(iss >> x >> y))
            continue;

        localCoords.emplace_back(x, y);
    }

    // последний элемент
    if (!localCoords.empty()) {
        Element e;
        for (auto& p : localCoords)
            e.nodes.push_back(
                getNodeIndex(p.first, p.second, nodes, nodeMap)
            );
        elements.push_back(e);
    }
}