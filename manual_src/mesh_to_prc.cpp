#include "oPRCFile.h"
#include <array>
#include <vector>
#include <fstream>
int main(int argc,char**argv){
 if(argc!=3)return 1;
 std::ifstream input(argv[1]);
 oPRCFile out{std::string(argv[2])};
 std::string id;
 while(input>>id){
   int nv,nt; double r,g,b; input>>nv>>nt>>r>>g>>b;
   std::vector<std::array<double,3>> v(nv);
   std::vector<std::array<uint32_t,3>> f(nt);
   for(auto &p:v) input>>p[0]>>p[1]>>p[2];
   for(auto &p:f) input>>p[0]>>p[1]>>p[2];
   if(!input)return 2;
   out.begingroup(id.c_str());
   PRCmaterial m(RGBAColour(r*.35,g*.35,b*.35,1),RGBAColour(r,g,b,1),RGBAColour(0,0,0,1),RGBAColour(.12,.12,.12,1),1,12);
   out.addTriangles(nv,(const double(*)[3])v.data(),nt,(const uint32_t(*)[3])f.data(),m,0,nullptr,nullptr,0,nullptr,nullptr,0,nullptr,nullptr,0,nullptr,nullptr,1.0);
   out.endgroup();
 }
 return out.finish()?0:3;
}
