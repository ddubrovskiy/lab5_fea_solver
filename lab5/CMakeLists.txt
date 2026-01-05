cmake_minimum_required(VERSION 3.10)
project(lab5 VERSION 1.0)

# Set C++ standard
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Add executable
add_executable(${PROJECT_NAME}
    src/main.cpp
)

# Include directories
target_include_directories(${PROJECT_NAME} PRIVATE include)

# Find and link packages (EXAMPLE - UNCOMMENT WHAT YOU NEED)
# find_package(Boost REQUIRED)
# target_link_libraries(${PROJECT_NAME} Boost::boost)

# find_package(OpenMP REQUIRED)
# target_link_libraries(${PROJECT_NAME} OpenMP::OpenMP_CXX)
