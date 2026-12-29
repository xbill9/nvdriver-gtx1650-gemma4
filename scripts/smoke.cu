// Compute on the GPU, then check every element on the CPU.
#include <cstdio>
#include <vector>
#include <chrono>
#include <cuda_runtime.h>
#define CK(x) do { cudaError_t e = (x); if (e) { printf("FAIL %s: %s\n", #x, cudaGetErrorString(e)); return 1; } } while (0)
__global__ void mix(const unsigned *a, unsigned *b, unsigned n) {
  unsigned i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < n) { unsigned v = a[i]; for (int k = 0; k < 256; k++) v = v * 1664525u + 1013904223u + i; b[i] = v; }
}
int main() {
  const unsigned n = 32u << 20;
  int c = 0; CK(cudaGetDeviceCount(&c));
  cudaDeviceProp p; CK(cudaGetDeviceProperties(&p, 0));
  int drv; CK(cudaDriverGetVersion(&drv));
  printf("%d device(s): %s, %zu MiB, CUDA driver API %d\n", c, p.name, p.totalGlobalMem >> 20, drv);
  std::vector<unsigned> h(n), r(n);
  for (unsigned i = 0; i < n; i++) h[i] = i * 2654435761u;
  unsigned *a, *b; CK(cudaMalloc(&a, n * 4ul)); CK(cudaMalloc(&b, n * 4ul));
  CK(cudaMemcpy(a, h.data(), n * 4ul, cudaMemcpyHostToDevice));
  auto t = std::chrono::steady_clock::now();
  for (int i = 0; i < 50; i++) mix<<<(n + 255) / 256, 256>>>(a, b, n);
  CK(cudaDeviceSynchronize());
  double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t).count();
  CK(cudaMemcpy(r.data(), b, n * 4ul, cudaMemcpyDeviceToHost));
  unsigned bad = 0;
  for (unsigned i = 0; i < n; i++) { unsigned v = h[i]; for (int k = 0; k < 256; k++) v = v * 1664525u + 1013904223u + i; bad += v != r[i]; }
  CK(cudaFree(a)); CK(cudaFree(b));
  printf("%s %u elements, %u wrong, 50 kernels in %.1f ms\n", bad ? "FAIL" : "PASS", n, bad, ms);
  return bad != 0;
}
