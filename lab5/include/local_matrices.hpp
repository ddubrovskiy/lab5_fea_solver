#pragma once
#include "types.hpp"
#include <cmath>
#include <iostream>

inline void localTri3(
    const Node& a,const Node& b,const Node& c,
    double k,double Ke[3][3])
{
    double A=0.5*std::fabs(
        (b.x-a.x)*(c.y-a.y)-(c.x-a.x)*(b.y-a.y));

    double bx[3]={b.y-c.y,c.y-a.y,a.y-b.y};
    double by[3]={c.x-b.x,a.x-c.x,b.x-a.x};

    for(int i=0;i<3;i++)
        for(int j=0;j<3;j++)
            Ke[i][j]=k*(bx[i]*bx[j]+by[i]*by[j])/(4*A);
}

inline void localQuad4(
    const Node n[4], double k, double Ke[4][4])
{
    for(int i=0;i<4;i++)
        for(int j=0;j<4;j++)
            Ke[i][j] = 0.0;

    static const double gp[2] = {-0.57735026919, 0.57735026919};
    static const double gw[2] = {1.0, 1.0};

    for(int ig=0; ig<2; ig++)
        for(int jg=0; jg<2; jg++)
        {
            double xi  = gp[ig];
            double eta = gp[jg];
            double w   = gw[ig] * gw[jg];

            double dNdxi[4] = {
                -(1-eta)/4,  (1-eta)/4,
                 (1+eta)/4, -(1+eta)/4
            };
            double dNdeta[4] = {
                -(1-xi)/4, -(1+xi)/4,
                 (1+xi)/4,  (1-xi)/4
            };

            double J[2][2] = {{0,0},{0,0}};
            for(int i=0;i<4;i++){
                J[0][0] += dNdxi[i]*n[i].x;
                J[0][1] += dNdxi[i]*n[i].y;
                J[1][0] += dNdeta[i]*n[i].x;
                J[1][1] += dNdeta[i]*n[i].y;
            }

            double detJ = J[0][0]*J[1][1] - J[0][1]*J[1][0];
            double absDetJ = std::abs(detJ);
            
            double invJ[2][2] = {
                {  J[1][1]/detJ, -J[0][1]/detJ },
                { -J[1][0]/detJ,  J[0][0]/detJ }
            };

            double dNdx[4], dNdy[4];
            for(int i=0;i<4;i++){
                dNdx[i] = invJ[0][0]*dNdxi[i] + invJ[0][1]*dNdeta[i];
                dNdy[i] = invJ[1][0]*dNdxi[i] + invJ[1][1]*dNdeta[i];
            }

            for(int i=0;i<4;i++)
                for(int j=0;j<4;j++)
                    Ke[i][j] += k *
                        (dNdx[i]*dNdx[j] + dNdy[i]*dNdy[j]) *
                        absDetJ * w;
        }
}