#include <iostream>
#include <fstream>
#include <vector>
#include "../include/json.hpp"
#include "../include/types.hpp"
#include "../include/json_parse.hpp"
#include "../include/assembly.hpp"
#include "../include/boundary_conditions.hpp"
#include "../include/mesh_loader.hpp"
#include "../include/materials.hpp"
#include "../include/solver.hpp"

void printMatrixK(const std::vector<std::vector<double>>& K)
{
    int N = K.size();
    std::cout << "Matrix K (" << N << "x" << N << "):\n";

    for (int i = 0; i < N; ++i) {
        for (int j = 0; j < N; ++j) {
            std::cout << std::setw(12)
                      << std::setprecision(6)
                      << std::fixed
                      << K[i][j] << " ";
        }
        std::cout << "\n";
    }
}

void printVectorF(const std::vector<double>& F)
{
    int N = F.size();
    std::cout << "Vector F (" << N << "):\n";

    for (int i = 0; i < N; ++i) {
        std::cout << "F[" << i << "] = "
                  << std::setprecision(6)
                  << std::fixed
                  << F[i] << "\n";
    }
}

void printUsage() {
    std::cout << "FEA solver - Finite Element Analysis for heat conduction\n";
    std::cout << "Usage: ./fea_solver <config_file> <mesh_file>\n";
    std::cout << "Arguments:\n";
    std::cout << "  config_file   : JSON configuration file\n";
    std::cout << "  mesh_file     : Mesh file\n";
    std::cout << "Example: ./fea_solver ../quad/geo ../quad/final_mesh.txt\n";
}

bool fileExists(const std::string& filename) {
    std::ifstream file(filename);
    return file.good();
}

int main(int argc, char* argv[]) {
    if (argc < 3) {
        std::cerr << "Error: Not enough arguments\n";
        printUsage();
        return 1;
    }

    std::string configFile = argv[1];
    std::string meshFile = argv[2];
    std::string outputPrefix = "output";

    if (argc >= 4) {
        outputPrefix = argv[3];
    }

    if (!fileExists(configFile)) {
        std::cerr << "Error: Config file '" << configFile << "' not found\n";
        return 1;
    }

    if (!fileExists(meshFile)) {
        std::cerr << "Error: Mesh file '" << meshFile << "' not found\n";
        return 1;
    }

    std::ifstream f(configFile);
    nlohmann::json cfg;
    f >> cfg;

    std::vector<Node> nodes;       
    std::vector<Element> elements; 
    loadMeshFromFile(meshFile, nodes, elements);

    Materials mats = parseMaterials(cfg);
    std::vector<double> k = mats.k;

    for (auto& e: elements) {
        Node c = elementCentroid(e, nodes);

        if (pointInInnerGeometry(c, cfg)) {
            e.material_id = 1;
        }
        else {
            e.material_id = 0;
        }
    }

    int N = nodes.size();
    std::vector<std::vector<double>> K(N, std::vector<double>(N, 0.0));
    std::vector<double> F(N, 0.0);

    assemble(elements, nodes, k, K, F);

    std::vector<ConvectionBC> convection;
    std::vector<HeatFluxBC> heat;
    std::vector<InsulationBC> insulation;

    parseBoundaryConditions(cfg, convection, heat, insulation);

    applyBoundaryConditions(elements, nodes, K, F, convection, heat);

    std::cout << "Assembly finished\n";

    std::vector<double> temperature;
    temperature = solveLinearSystem(K, F);
    
    printMatrixK(K);
    printVectorF(F);

    if (!temperature.empty()) {
        double minTemp = *std::min_element(temperature.begin(), temperature.end());
        double maxTemp = *std::max_element(temperature.begin(), temperature.end());
        double avgTemp = 0.0;
        for (double t : temperature) avgTemp += t;
        avgTemp /= temperature.size();
        
        std::cout << "\nTemperature results:" << std::endl;
        std::cout << "  Minimum: " << minTemp << std::endl;
        std::cout << "  Maximum: " << maxTemp << std::endl;
        std::cout << "  Average: " << avgTemp << std::endl;
        
        saveResults(temperature, nodes, outputPrefix + "_temperature.txt");
        
        std::ofstream simple(outputPrefix + "_simple.txt");
        simple << "x\ty\ttemperature\n";
        for (size_t i = 0; i < nodes.size(); i++) {
            simple << nodes[i].x << "\t" << nodes[i].y << "\t" << temperature[i] << "\n";
        }
        simple.close();
        
        std::cout << "\nResults saved:" << std::endl;
        std::cout << "  " << outputPrefix << "_temperature.txt" << std::endl;
        std::cout << "  " << outputPrefix << "_simple.txt" << std::endl;
    } else {
        std::cerr << "Error: Failed to solve system" << std::endl;
    }

    return 0;
}