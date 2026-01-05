#pragma once
#include "types.hpp"
#include "geometry.hpp"
#include <cmath>

static const double gp[2]={-0.57735026919,0.57735026919};
static const double gw[2]={1,1};

inline double tabulatedQ(
    const Node& p,const BoundarySegment& s,
    const std::vector<double>& q)
{
    double L=std::hypot(s.b.x-s.a.x,s.b.y-s.a.y);
    double t=std::hypot(p.x-s.a.x,p.y-s.a.y)/L;
    int id=int(t*q.size());
    if(id<0)id=0;
    if(id>=int(q.size()))id=q.size()-1;
    return q[id];
}

void applyBoundaryConditions(
    const std::vector<Element>& elements,
    const std::vector<Node>& nodes,
    std::vector<std::vector<double>>& K,
    std::vector<double>& F,
    const std::vector<ConvectionBC>& convection,
    const std::vector<HeatFluxBC>& heat)
{
    for(const auto& e:elements){
        int nn=e.nodes.size();
        for(int i=0;i<nn;i++){
            int j=(i+1)%nn;
            int ni=e.nodes[i], nj=e.nodes[j];
            const Node& n1=nodes[ni];
            const Node& n2=nodes[nj];

            for(const auto& bc:convection)
                for(const auto& s:bc.segments){
                    if(edgeOnBoundary(n1,n2,s)){
                        double L=std::hypot(n2.x-n1.x,n2.y-n1.y);
                        for(int g=0;g<2;g++){
                            double xi=0.5*(gp[g]+1);
                            double w=gw[g]*0.5*L;
                            double Ni=1-xi, Nj=xi;
                            K[ni][ni]+=bc.alpha*Ni*Ni*w;
                            K[ni][nj]+=bc.alpha*Ni*Nj*w;
                            K[nj][ni]+=bc.alpha*Nj*Ni*w;
                            K[nj][nj]+=bc.alpha*Nj*Nj*w;
                            F[ni]+=bc.alpha*bc.Tinf*Ni*w;
                            F[nj]+=bc.alpha*bc.Tinf*Nj*w;
                        }
                    }
                }

            for(const auto& bc:heat)
                for(const auto& s:bc.segments){
                    if(edgeOnBoundary(n1,n2,s)){
                        double L=std::hypot(n2.x-n1.x,n2.y-n1.y);
                        for(int g=0;g<2;g++){
                            double xi=0.5*(gp[g]+1);
                            double w=gw[g]*0.5*L;
                            Node p{n1.x+xi*(n2.x-n1.x),n1.y+xi*(n2.y-n1.y)};
                            double qv=tabulatedQ(p,s,bc.q_values);
                            F[ni]+=qv*(1-xi)*w;
                            F[nj]+=qv*xi*w;
                        }
                    }
                }
        }
    }
}