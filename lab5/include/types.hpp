#pragma once
#include <vector>

struct Node {
    double x, y;
};

struct Element {
    std::vector<int> nodes; // 3 или 4
    int material_id;
};

struct BoundarySegment {
    Node a, b;
};

struct BoundaryEdge {
    int n1, n2;
    int element_id;
    int local_edge_id;
};

struct ConvectionBC {
    std::vector<BoundarySegment> segments;
    double alpha;
    double Tinf;
};

struct HeatFluxBC {
    std::vector<BoundarySegment> segments;
    std::vector<double> q_values;
};

struct InsulationBC {
    std::vector<BoundarySegment> segments;
};

enum class BCType {
    NONE,
    CONVECTION,
    HEAT_FLUX,
    INSULATION
};

struct BoundaryConditionOnEdge {
    BCType type;
    int bc_id;
};