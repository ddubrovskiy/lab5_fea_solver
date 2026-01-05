#pragma once
#include "./types.hpp"
#include "./json.hpp"
#include <iostream>
using json = nlohmann::json;

void parseBoundaryConditions(
    const json& cfg,
    std::vector<ConvectionBC>& convection,
    std::vector<HeatFluxBC>& heat,
    std::vector<InsulationBC>& insulation)
{
    std::cout << "Convection" << std::endl;
    for (const auto& bc : cfg["boundary_conditions"]["convection"]) {
        ConvectionBC c;
        c.alpha = bc["alpha"];
        c.Tinf  = bc["T_inf"];
        for (const auto& s : bc["sides"])
            c.segments.push_back({{s[0][0],s[0][1]},{s[1][0],s[1][1]}});
        convection.push_back(c);
    }
    for (const auto& c: convection) {
        for (int i = 0; i < c.segments.size(); i++) {
            std::cout << "[" << "(" << c.segments.at(i).a.x << "," << c.segments.at(i).a.y << ")("<< c.segments.at(i).b.x << "," << c.segments.at(i).b.y << ")]" << "   alpha=" << c.alpha << " Tinf" << c.Tinf << std::endl;
        }
    }


    std::cout << "Heat" << std::endl;
    for (const auto& bc : cfg["boundary_conditions"]["heat"]) {
        HeatFluxBC h;
        for (double q : bc["q_values"]) h.q_values.push_back(q);
        for (const auto& s : bc["sides"])
            h.segments.push_back({{s[0][0],s[0][1]},{s[1][0],s[1][1]}});
        heat.push_back(h);
    }
    for (const auto& c: heat) {
        for (int i = 0; i < c.segments.size(); i++) {
            for (int j = 0; j < c.q_values.size(); j++) {
                std::cout << "[" << "(" << c.segments.at(i).a.x << "," << c.segments.at(i).a.y << ")("<< c.segments.at(i).b.x << "," << c.segments.at(i).b.y << ")]" << "   q=" << c.q_values[j] << std::endl;
        
            }
   
        }
    }
    
    std::cout << "Insulation" << std::endl;
    for (const auto& bc : cfg["boundary_conditions"]["insulation"]) {
        InsulationBC i;
        for (const auto& s : bc["sides"])
            i.segments.push_back({{s[0][0],s[0][1]},{s[1][0],s[1][1]}});
        insulation.push_back(i);
    }
    for (const auto& c: insulation) {
        for (int i = 0; i < c.segments.size(); i++) {
            std::cout << "[" << "(" << c.segments.at(i).a.x << "," << c.segments.at(i).a.y << ")("<< c.segments.at(i).b.x << "," << c.segments.at(i).b.y << ")]" << std::endl;
        }
    }
}