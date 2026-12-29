// Write address-derived patterns, copy on the GPU, count mismatches on the GPU. Prints errors and copy speed.
#include <cstdio>
#include <cstdlib>
#include <chrono>
#include <cuda_runtime.h>
#define CK(x) do { cudaError_t err_ = (x); if (err_) { printf("FAIL %s: %s\n", #x, cudaGetErrorString(err_)); return 1; } } while (0)
__device__ unsigned h(unsigned i, unsigned s){ unsigned x=i*2654435761u^s; x^=x>>15; x*=2246822519u; x^=x>>13; return x; }
__global__ void fill(unsigned*a,size_t n,unsigned s){ for(size_t i=blockIdx.x*(size_t)blockDim.x+threadIdx.x;i<n;i+=(size_t)gridDim.x*blockDim.x) a[i]=h(i,s); }
__global__ void chk(const unsigned*a,size_t n,unsigned s,unsigned long long*e){ unsigned c=0; for(size_t i=blockIdx.x*(size_t)blockDim.x+threadIdx.x;i<n;i+=(size_t)gridDim.x*blockDim.x) c+=a[i]!=h(i,s); if(c) atomicAdd(e,(unsigned long long)c); }
int main(int c,char**v){
  int rounds=c>1?atoi(v[1]):12; size_t half=768ull<<20,n=half/4; unsigned *a,*b; unsigned long long *e,bad=0; double cp=0;
  CK(cudaMalloc(&a,half)); CK(cudaMalloc(&b,half)); CK(cudaMalloc(&e,8)); CK(cudaMemset(e,0,8));
  for(int r=0;r<rounds;r++){ unsigned s=r*0x9e3779b9u^(r&1?0xffffffffu:0);
    fill<<<4096,256>>>(a,n,s); CK(cudaDeviceSynchronize());
    auto t=std::chrono::steady_clock::now(); for(int k=0;k<8;k++){ CK(cudaMemcpy(k&1?a:b,k&1?b:a,half,cudaMemcpyDeviceToDevice)); } CK(cudaDeviceSynchronize());
    cp+=std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count();
    chk<<<4096,256>>>(a,n,s,e); chk<<<4096,256>>>(b,n,s,e); CK(cudaDeviceSynchronize()); }
  CK(cudaMemcpy(&bad,e,8,cudaMemcpyDeviceToHost));
  printf("%s memtest %llu errors, copy %.1f GB/s\n",bad?"FAIL":"PASS",bad,rounds*8*2.0*half/cp/1e9); return bad!=0; }
