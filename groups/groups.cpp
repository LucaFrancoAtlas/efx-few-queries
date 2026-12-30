// Independent finite check of the column and Hall arguments for m=2n+2.
// No solver, matching algorithm or choice of category. See GROUPS.md.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using Mask = std::uint64_t;
Mask bit(int i) { return Mask(1)<<i; }
int size_of(Mask x) { return __builtin_popcountll(x); }
int first(Mask x) { return __builtin_ctzll(x); }
int e(int i,int j) { return (i<j) ^ (std::abs(i-j)==1); }

int h, code, subset;
void require(bool ok, const char* claim) {
    if (!ok) {
        std::cerr << "FAIL: " << claim << ", h=" << h << ", base3 code="
                  << code << ", subset mask=" << subset << '\n';
        throw std::runtime_error("inspect witness");
    }
}
void columns() {
    // All off-diagonal entries are inspected, including all possible omissions.
    for (int j=0; j<h; ++j) {
        int ones=0;
        for(int i=0; i<h; ++i) if(i!=j) {
            require(e(i,j)!=e(j,i),"antisymmetry");
            ones+=e(i,j);
        }
        require(ones>0 && ones<h-1,"nonconstant column");
        for (int t=0; t<h; ++t) if(t!=j) {
            int m=ones-e(t,j);
            bool start=(j==0 && t==1) || (j==1 && t==2);
            bool end=(j==h-2 && t==h-3) || (j==h-1 && t==h-2);
            require((m==0)==start && (m==h-2)==end,"exceptional column and value");
        }
        for (int k=0; k<j; ++k) {
            int d=j-k, diff=0;
            for (int i=0; i<h; ++i) if(i!=j && i!=k) diff+=e(i,j)!=e(i,k);
            int interior=d==2 ? 1 : std::max(0,d-3);
            require(diff==interior+(k>0)+(j<h-1),"column distance formula");
            require(0<diff && diff<h-2,"pair has agreement and disagreement");
        }
    }
}

struct Counts {
    Mask profiles=0, groups=0, no_long=0, short_excess=0;
    Mask A0=0, A1=0, B=0, B3=0, B4=0, against3=0, against4=0;
};

void groups() {
    const int all=int(bit(h))-1;
    const Mask blocks=bit(2*h)-1, anchors=3*bit(2*h), U=blocks|anchors;
    const Mask even=U/3, odd=2*even; // item masks, no c items
    const auto both=[=](Mask x) { return (x&even) && (x&odd); };
    std::vector<Mask> pairmask(all+1), missing(all+1);
    std::vector<std::array<Mask,3>> choices(h);
    for(int s=1; s<=all; ++s) pairmask[s]=pairmask[s&(s-1)] | (3*bit(2*first(s)));
    for(int i=0; i<h; ++i) {
        choices[i][0]=3*bit(2*i);
        for(int b=0;b<=1;++b) {
            Mask x=bit(2*h+b);
            for (int j=0;j<h;++j) if(i!=j) x|=bit(2*j+(b^e(i,j)));
            choices[i][1+b]=x;
        }
    }

    int profiles=1;
    for(int i=0;i<h;++i) profiles*=3;
    Counts C;
    std::vector<Mask> chosen(h);
    for(code=0;code<profiles;++code) {
        ++C.profiles;
        int n=code, L[2]={}, long_rows=0;
        Mask F=U;
        subset=all;
        for(int i=0;i<h;++i,n/=3) {
            int x=n%3;
            chosen[i]=choices[i][x];
            F&=~chosen[i];
            if (x) L[x-1]|=int(bit(i));
        }
        long_rows=L[0]|L[1];
        const int q=size_of(long_rows), p=h-q, f=size_of(F);
        const Mask pool=pairmask[long_rows]|anchors;
        require(!(F&~pool),"F outside permitted pool");
        require(p ? f<=3 : f<=1,"global bound");
        if (!p && (!L[0] || !L[1])) require(F==bit(2*h+bool(L[0])),"constant all-long F");
        if (!f) require(q>=3 && L[0] && L[1],"empty F needs mixed bits and q>=3");
        if (f==3) require(p>=2 && (!L[0] || !L[1]) && both(F),"case f=3");
        if (f==3) {
            // For a (1,1) split, the fourth item balances the two types.
            Mask need=size_of(F&even)==2 ? odd : even;
            require(pool&~F&need,"balancing item");
        } else if (q) require(both(pool&~F),"free item of either type");
        else require(F==anchors && both(blocks),"only short rows");

        // Test both tie choices for the majority bit when f=0.
        const int upper=std::max(size_of(L[0]),size_of(L[1]));
        Mask candidate[2]={pool&~F,pool&~F};
        if (!f) for(int b=0;b<=1;++b) candidate[b]&=~bit(2*h+1-b);
        int a_count=0;
        missing[0]=U;
        for(subset=1;subset<=all;++subset) {
            ++C.groups;
            const int s=subset, out=all^s, j=size_of(out);
            const int inside=s&long_rows, k=size_of(inside), absent_long=q-k;
            const Mask W=missing[s]=missing[s&(s-1)] & ~chosen[first(s)];
            const int w=size_of(W);
            if(!k) {
                ++C.no_long;
                if(w>3+j) ++C.short_excess; // diagnostic for omitting the hypothesis
                require(W==(pairmask[out]|anchors),"short-only union");
                continue;
            }
            const Mask D=W&pairmask[inside], outside=W&pairmask[out];
            const int same=!(s&L[0]) || !(s&L[1]);
            const int rest=bool(s&L[1]); // used only in the uniform case
            require(!(W&pairmask[s^inside]),"covered short blocks");
            require(size_of(D)<=2,"at most two inside items");
            if(k==1) require(D==pairmask[inside],"lone long row");
            else require(!(D&(D>>1)&even),"inside block entirely absent");
            if(same && size_of(D)==2) require(both(D),"two inside types");
            require(!(outside&(outside>>1)&even),"outside block entirely absent");
            require((W&anchors)==(same ? bit(2*h+1-rest) : 0),"missed anchor");
            require(w<=3+j,"generic bound");
            if(k==h-1 && outside) require(!D,"single outside deficit");
            if(k==h-1 && same) require(size_of(D)<=1,"one omitted with same bits");
            if(k==h-2 && same) require(size_of(outside)<2,"two omitted with same bits");
            if(!p) {
                if(j) require(w<=2*j,"all-long nontrivial subset");
                continue;
            }
            // From here p>=1. In a long-only group add the uncovered c items.
            const bool long_only=k==h-j;
            const int fresh=w-f;
            if(!absent_long) require(fresh<=j,"omitted short rows");
            if(absent_long==1)
                require(!((W&~F)&pairmask[out&long_rows]),"one omitted long block");
            if(long_only && f>=2) {
                if(f==2 && j==1) require(!outside,"tight long-only group");
                require(2+fresh<=2*j,"r=2 or 3 for f>=2");
            }
            if(fresh<=2*j) continue;
            require(!long_only && fresh==2*j+1 && same,"critical group form");
            if(j==1) {
                ++a_count;
                require(absent_long==1 && f<=1 && size_of(L[1-rest])==1,"critical A");
                if(f) ++C.A1; else ++C.A0;
                // The omitted row must cover the two fresh inside items.
                // Their labels differ, so by antisymmetry the two rows hit
                // different labels back in the omitted row's block.
                require(!f,"stronger A statement: F empty");
            } else {
                require(j==2 && absent_long==2 && !f && w==5,"critical B");
                ++C.B;
                C.B3+=q==3;
                C.B4+=q==4;
            }
            require(both(D&~F) && (W&~F&anchors),"critical fresh items");
            for(int b=0;b<=1;++b) {
                if(!f && size_of(L[b])!=upper) continue;
                if(!f && (W&bit(2*h+1-b))) continue; // already hit by z
                if(!f) {
                    require(j==2 && (q==3 || (q==4 && upper==2)),"other rest bit");
                    if(q==3) ++C.against3; else ++C.against4;
                }
                candidate[b]&=D; // y must hit every remaining critical group
            }
        }
        require(a_count<=1,"uniqueness of A");
        if(f<=1) for(int b=0;b<=1;++b)
            if(f || size_of(L[b])==upper) require(both(candidate[b]),"joint y of either type");
    }
    require(C.profiles==Mask(profiles) && C.groups==Mask(profiles)*all,"coverage");
    require(C.against3 && C.against4 && C.A0 && !C.A1,"critical cases exercised");
    std::cout << h << ' ' << C.profiles << ' ' << C.groups << ' ' << C.no_long << ' '
              << C.short_excess << ' ' << C.A0 << ' ' << C.A1 << ' ' << C.B << ' '
              << C.B3 << ' ' << C.B4 << ' ' << C.against3 << ' ' << C.against4 << '\n';
}
int main(int argc,char** argv) {
    try {
        int last=10;
        if(argc==2 && std::string(argv[1])=="--extended") last=11;
        else if(argc!=1) throw std::runtime_error("usage: groups [--extended]");
        for(h=6;h<=128;++h) columns();
        std::cout << "Off-diagonal column tests h=6..128 passed\n"
                     "h profiles groups short_only excess_unrestricted A_f0 A_f1 B B_q3 B_q4 y_q3 y_q4\n";
        for(h=6;h<=last;++h) groups();
        std::cout << "COMPLETE h=6.." << last << '\n';
    } catch (const std::exception& ex) {
        std::cerr << "INCOMPLETE: " << ex.what() << '\n';
        return 1;
    }
}
