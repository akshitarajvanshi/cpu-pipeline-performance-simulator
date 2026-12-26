#include <iostream>
#include <sstream>
#include <vector>
#include <array>
#include <algorithm>
#include <stdexcept>
using namespace std;
struct Ins {string op; int d=-1,a=-1,b=-1;};
int reg(string s){if(s.size()<2 || s[0]!='R') throw runtime_error("Expected R0-R31"); size_t n; int r=stoi(s.substr(1),&n); if(n!=s.size()-1||r<0||r>31) throw runtime_error("Invalid register"); return r;}
int main(int argc,char**argv){try{
 bool f=argc>1 && string(argv[1])=="on"; vector<Ins> p; string line;
 while(getline(cin,line)){line=line.substr(0,line.find('#')); replace(line.begin(),line.end(),',',' '); istringstream ss(line); Ins i; string x,y,z,extra; if(!(ss>>i.op))continue; if(i.op=="NOP"){if(ss>>extra)throw runtime_error("NOP takes no operands");}else if(i.op=="ADD"||i.op=="SUB"||i.op=="AND"||i.op=="OR"||i.op=="XOR"){if(!(ss>>x>>y>>z)||ss>>extra)throw runtime_error("Expected three registers");i.d=reg(x);i.a=reg(y);i.b=reg(z);}else if(i.op=="LOAD"||i.op=="STORE"){if(!(ss>>x>>y)||ss>>extra)throw runtime_error("Expected two registers");if(i.op=="LOAD"){i.d=reg(x);i.a=reg(y);}else{i.a=reg(x);i.b=reg(y);}}else throw runtime_error("Unsupported opcode: "+i.op);p.push_back(i);if(p.size()>200)throw runtime_error("Maximum 200 instructions");}
 if(p.empty())throw runtime_error("Enter instructions");
 array<int,32> writer;writer.fill(-1);vector<int> ex,wb;int prevID=0,stalls=0,hazards=0; cout<<"instruction,IF,ID,EX,MEM,WB,stalls,dependency\n";
 for(int j=0;j<(int)p.size();j++){auto i=p[j];int id= j?prevID+1:2;int fetch=id-1;int start=id+1;string deps;for(int r:{i.a,i.b}){if(r<0||writer[r]<0)continue;int k=writer[r];int ready=f?ex[k]+(p[k].op=="LOAD"?2:1):wb[k]+1;if(ready>id+1){if(!deps.empty())deps+=";";deps+="R"+to_string(r)+" from I"+to_string(k+1);}start=max(start,ready);}int s=start-id-1;stalls+=s;if(s)hazards++;prevID=id+s;ex.push_back(start);wb.push_back(start+2);if(i.d>=0)writer[i.d]=j;cout<<j+1<<','<<fetch<<','<<id<<','<<start<<','<<start+1<<','<<start+2<<','<<s<<','<<deps<<'\n';}
 }catch(exception&e){cerr<<e.what()<<'\n';return 1;}}
