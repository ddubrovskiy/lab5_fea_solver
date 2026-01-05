#pragma once
#include "types.hpp"
#include "local_matrices.hpp"

void assemble(
    const std::vector<Element>& elements,
    const std::vector<Node>& nodes,
    const std::vector<double>& k,
    std::vector<std::vector<double>>& K,
    std::vector<double>& F)
{
    for(const auto& e:elements){
        if(e.nodes.size()==3){
            double Ke[3][3];
            localTri3(
                nodes[e.nodes[0]],
                nodes[e.nodes[1]],
                nodes[e.nodes[2]],
                k[e.material_id],Ke);
            for(int i=0;i<3;i++)
                for(int j=0;j<3;j++)
                    K[e.nodes[i]][e.nodes[j]]+=Ke[i][j];
        }
        if(e.nodes.size()==4){
            Node n[4];
            for(int i=0;i<4;i++) n[i]=nodes[e.nodes[i]];
            double Ke[4][4];
            localQuad4(n,k[e.material_id],Ke);
            for(int i=0;i<4;i++)
                for(int j=0;j<4;j++)
                    K[e.nodes[i]][e.nodes[j]]+=Ke[i][j];
        }
    }
}