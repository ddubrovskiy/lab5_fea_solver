#pragma once
#include "types.hpp"
#include <cmath>
#include "json.hpp"
#include <iostream>
using json = nlohmann::json;

inline double cross(const Node& a,const Node& b,const Node& c){
    return (b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);
}

inline double cross2d(double ax, double ay, double bx, double by) {
    return ax * by - ay * bx;
}

inline double dot2d(double ax, double ay, double bx, double by) {
    return ax * bx + ay * by;
}

double distancePointToSegment(
    const Node& p,
    const Node& a,
    const Node& b,
    double& t)
{
    double dx = b.x - a.x;
    double dy = b.y - a.y;
    double L2 = dx*dx + dy*dy;

    t = ((p.x - a.x)*dx + (p.y - a.y)*dy) / L2;

    if (t < 0) t = 0;
    if (t > 1) t = 1;

    double px = a.x + t*dx;
    double py = a.y + t*dy;

    return std::hypot(p.x - px, p.y - py);
}

inline bool areSegmentsCollinear(
    const Node& n1, const Node& n2,
    const Node& a,  const Node& b,
    double eps
){
    double v1x = n2.x - n1.x;
    double v1y = n2.y - n1.y;
    double v2x = b.x  - a.x;
    double v2y = b.y  - a.y;

    double len1 = std::hypot(v1x, v1y);
    double len2 = std::hypot(v2x, v2y);

    if (len1 < 1e-14 || len2 < 1e-14)
        return false;

    v1x /= len1; v1y /= len1;
    v2x /= len2; v2y /= len2;

    double cross = cross2d(v1x, v1y, v2x, v2y);
    return std::abs(cross) < eps;
}

bool edgeOnBoundary(
    const Node& n1,
    const Node& n2,
    const BoundarySegment& s
){
    Node mid{
        0.5*(n1.x + n2.x),
        0.5*(n1.y + n2.y)
    };

    double eps = std::sqrt((n2.x - n1.x)*(n2.x - n1.x) + (n2.y - n1.y)*(n2.y - n1.y))/2;
    double t;
    double d = distancePointToSegment(mid, s.a, s.b, t);

    bool flag = areSegmentsCollinear(n1, n2, s.a, s.b, 1e-6);


    return (d < eps && t >= 0.0 && t <= 1.0 && flag);
}

Node elementCentroid(Element& el, std::vector<Node>& nodes) {
    Node centroid = {0.0, 0.0};

    for (int node_id: el.nodes) {
        centroid.x += nodes[node_id].x;
        centroid.y += nodes[node_id].y;
    }

    centroid.x /= static_cast<double>(el.nodes.size());
    centroid.y /= static_cast<double>(el.nodes.size());
    
    return centroid;
}

bool pointInPolygon(const Node& p,
                    const std::vector<Node>& poly)
{
    bool inside = false;
    int n = poly.size();

    for (int i = 0, j = n - 1; i < n; j = i++) {
        const Node& a = poly[i];
        const Node& b = poly[j];

        if ( ((a.y > p.y) != (b.y > p.y)) &&
             (p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x) )
        {
            inside = !inside;
        }
    }
    return inside;
}

bool pointInInnerGeometry(const Node& p,
                          const json& cfg)
{
    // Внутренняя геометрия — geometries[1]
    const auto& geom = cfg["geometries"][1];

    std::vector<Node> polygon;
    for (const auto& v : geom["outer"]) {
        polygon.push_back({
            v["x"].get<double>(),
            v["y"].get<double>()
        });
    }

    return pointInPolygon(p, polygon);
}

std::vector<BoundaryEdge> findBoundaryEdges(
    const std::vector<Element>& elements
){
    // key = (min_node, max_node)
    std::map<std::pair<int,int>,
             std::vector<std::pair<int,int>>> edgeMap;
    // value: (element_id, local_edge_id)

    for (int eid = 0; eid < (int)elements.size(); ++eid) {
        const auto& e = elements[eid];
        int nn = e.nodes.size();

        for (int i = 0; i < nn; ++i) {
            int a = e.nodes[i];
            int b = e.nodes[(i+1)%nn];

            int lo = std::min(a,b);
            int hi = std::max(a,b);

            edgeMap[{lo,hi}].push_back({eid, i});
        }
    }

    std::vector<BoundaryEdge> boundary;

    for (const auto& [key, owners] : edgeMap) {
        if (owners.size() == 1) {
            boundary.push_back({
                key.first,
                key.second,
                owners[0].first,
                owners[0].second
            });
        }
    }

    return boundary;
}
