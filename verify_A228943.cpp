#include <bits/stdc++.h>
using namespace std;

int main(){
    const long long N=735134400;
    const long long size=N/2; // index i represents odd 2i+1 below N
    vector<unsigned char> s(size,1);
    s[0]=0;
    long long r=sqrt((long double)N);
    for(long long p=3;p<=r;p+=2){
        if(s[(p-1)/2]){
            for(long long j=(p*p-1)/2;j<size;j+=p)s[j]=0;
        }
    }
    auto countPairs=[&](long long h)->long long{
        long long m=h/2,total=0;
        for(long long i=1;2*i+1<=m;i++){
            if(s[i] && s[m-i-1]) total++;
        }
        return total;
    };
    cout << "698377680 " << countPairs(698377680) << "\n";
    cout << "735134400 " << countPairs(735134400) << "\n";
}
