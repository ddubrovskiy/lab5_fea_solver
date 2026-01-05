#pragma once
#include <vector>
#include <cmath>
#include <iostream>
#include <algorithm>
#include <fstream>
#include "types.hpp"

// Решение СЛАУ методом Гаусса с выбором главного элемента
std::vector<double> solveLinearSystem(std::vector<std::vector<double>> A, 
                                      std::vector<double> b) {
    int n = b.size();
    if (n == 0) return {};
    
    // Проверка размеров
    if (A.size() != n) {
        std::cerr << "Error: Matrix rows " << A.size() 
                  << " != vector size " << n << std::endl;
        return std::vector<double>(n, 0.0);
    }
    
    for (int i = 0; i < n; i++) {
        if (A[i].size() != n) {
            std::cerr << "Error: Matrix not square at row " << i 
                      << " (size " << A[i].size() << ")" << std::endl;
            return std::vector<double>(n, 0.0);
        }
    }
    
    std::cout << "Solving system of " << n << " equations..." << std::endl;
    
    // Прямой ход метода Гаусса
    for (int i = 0; i < n; i++) {
        // Поиск максимального элемента в столбце i, начиная с i-й строки
        double maxVal = std::abs(A[i][i]);
        int maxRow = i;
        
        for (int k = i + 1; k < n; k++) {
            if (std::abs(A[k][i]) > maxVal) {
                maxVal = std::abs(A[k][i]);
                maxRow = k;
            }
        }
        
        // Перестановка строк, если нужно
        if (maxRow != i) {
            std::swap(A[i], A[maxRow]);
            std::swap(b[i], b[maxRow]);
        }
        
        // Проверка на нулевой диагональный элемент
        if (std::abs(A[i][i]) < 1e-15) {
            std::cerr << "Warning: Zero diagonal element at row " << i 
                      << ", using 1e-12" << std::endl;
            A[i][i] = 1e-12;
        }
        
        // Нормализация i-й строки
        double pivot = A[i][i];
        for (int j = i; j < n; j++) {
            A[i][j] /= pivot;
        }
        b[i] /= pivot;
        
        // Исключение переменной из последующих строк
        for (int k = i + 1; k < n; k++) {
            double factor = A[k][i];
            if (std::abs(factor) > 1e-15) {
                for (int j = i; j < n; j++) {
                    A[k][j] -= factor * A[i][j];
                }
                b[k] -= factor * b[i];
            }
        }
    }
    
    // Обратный ход
    std::vector<double> x(n, 0.0);
    for (int i = n - 1; i >= 0; i--) {
        x[i] = b[i];
        for (int j = i + 1; j < n; j++) {
            x[i] -= A[i][j] * x[j];
        }
    }
    
    // Проверка решения (опционально)
    double maxError = 0.0;
    for (int i = 0; i < n; i++) {
        double sum = 0.0;
        for (int j = 0; j < n; j++) {
            sum += A[i][j] * x[j];
        }
        double error = std::abs(sum - b[i]);
        if (error > maxError) maxError = error;
    }
    
    std::cout << "Max residual error: " << maxError << std::endl;
    
    return x;
}

// Альтернативный метод: LDLT разложение для симметричных матриц
std::vector<double> solveSymmetricSystem(const std::vector<std::vector<double>>& K,
                                         const std::vector<double>& F) {
    int n = F.size();
    if (n == 0) return {};
    
    std::vector<std::vector<double>> L(n, std::vector<double>(n, 0.0));
    std::vector<double> D(n, 0.0);
    
    // LDLT разложение
    for (int i = 0; i < n; i++) {
        // Вычисляем L[i][j] для j < i
        for (int j = 0; j < i; j++) {
            double sum = 0.0;
            for (int k = 0; k < j; k++) {
                sum += L[i][k] * L[j][k] * D[k];
            }
            L[i][j] = (K[i][j] - sum) / D[j];
        }
        
        // Вычисляем D[i]
        double sum = K[i][i];
        for (int k = 0; k < i; k++) {
            sum -= L[i][k] * L[i][k] * D[k];
        }
        D[i] = sum;
        L[i][i] = 1.0;
    }
    
    // Решение L*y = F
    std::vector<double> y(n, 0.0);
    for (int i = 0; i < n; i++) {
        double sum = F[i];
        for (int j = 0; j < i; j++) {
            sum -= L[i][j] * y[j];
        }
        y[i] = sum;
    }
    
    // Решение D*z = y
    std::vector<double> z(n, 0.0);
    for (int i = 0; i < n; i++) {
        z[i] = y[i] / D[i];
    }
    
    // Решение L^T*x = z
    std::vector<double> x(n, 0.0);
    for (int i = n - 1; i >= 0; i--) {
        double sum = z[i];
        for (int j = i + 1; j < n; j++) {
            sum -= L[j][i] * x[j];  // L^T[i][j] = L[j][i]
        }
        x[i] = sum;
    }
    
    return x;
}

// Функция для сохранения результатов
void saveResults(const std::vector<double>& solution, 
                 const std::vector<Node>& nodes,
                 const std::string& filename = "results.txt") {
    std::ofstream out(filename);
    if (!out) {
        std::cerr << "Cannot open file: " << filename << std::endl;
        return;
    }
    
    out << "NodeID\tX\tY\tTemperature\n";
    for (size_t i = 0; i < solution.size(); i++) {
        out << i << "\t" << nodes[i].x << "\t" << nodes[i].y 
            << "\t" << solution[i] << "\n";
    }
    out.close();
    std::cout << "Results saved to " << filename << std::endl;
}

// Функция для сохранения в VTK формате (для ParaView)
void saveVTK(const std::vector<Node>& nodes,
             const std::vector<Element>& elements,
             const std::vector<double>& temperature,
             const std::string& filename = "result.vtk") {
    std::ofstream vtk(filename);
    if (!vtk) {
        std::cerr << "Cannot open file: " << filename << std::endl;
        return;
    }
    
    int nNodes = nodes.size();
    int nCells = elements.size();
    
    // Подсчитываем размер списка ячеек
    int listSize = 0;
    for (const auto& el : elements) {
        listSize += 1 + el.nodes.size();  // тип + узлы
    }
    
    // Заголовок VTK
    vtk << "# vtk DataFile Version 3.0\n";
    vtk << "Temperature Field\n";
    vtk << "ASCII\n";
    vtk << "DATASET UNSTRUCTURED_GRID\n\n";
    
    // Точки (узлы)
    vtk << "POINTS " << nNodes << " float\n";
    for (const auto& node : nodes) {
        vtk << node.x << " " << node.y << " 0.0\n";
    }
    vtk << "\n";
    
    // Ячейки (элементы)
    vtk << "CELLS " << nCells << " " << listSize << "\n";
    for (const auto& el : elements) {
        vtk << el.nodes.size();
        for (int nodeId : el.nodes) {
            vtk << " " << nodeId;
        }
        vtk << "\n";
    }
    vtk << "\n";
    
    // Типы ячеек
    vtk << "CELL_TYPES " << nCells << "\n";
    for (const auto& el : elements) {
        if (el.nodes.size() == 3) {
            vtk << "5\n";  // VTK_TRIANGLE
        } else if (el.nodes.size() == 4) {
            vtk << "9\n";  // VTK_QUAD
        } else {
            vtk << "7\n";  // VTK_POLYGON
        }
    }
    vtk << "\n";
    
    // Данные в точках (температура)
    vtk << "POINT_DATA " << nNodes << "\n";
    vtk << "SCALARS Temperature float 1\n";
    vtk << "LOOKUP_TABLE default\n";
    for (double temp : temperature) {
        vtk << temp << "\n";
    }
    
    vtk.close();
    std::cout << "VTK file saved to " << filename << std::endl;
}