# S1 hardware and software stack

## Measured GPU environment

The measured run used a Tesla T4 (compute capability 7.5, 15,360 MiB) on Linux x86_64 with two reported CPU cores. The host reported NVIDIA driver 580.82.07. PyTorch was `2.14.1+cu130`, its bundled CUDA runtime was 13.0, and cuDNN reported 92800 (9.2.800). PyTorch detected the GPU and the benchmark marked the runs valid. The laptop used for S2 was Windows 10, Python 3.13.2 and eight CPU workers; spawn and the local IO server both passed their environment checks.

```text
Tesla T4 (sm_75) → NVIDIA driver 580.82.07 → PyTorch CUDA wheel (cu130)
                → CUDA runtime 13.0 → cuDNN 9.2.800 → ResNet-18 pipeline
```

The driver owns access to the physical GPU. The CUDA runtime and libraries in the PyTorch wheel issue work through that driver; cuDNN supplies optimized neural-network kernels. The wheel can include a newer CUDA runtime than the host toolkit because it carries its runtime libraries, but the installed driver still needs to support that runtime's driver API.

## Compatibility questions

1. A wheel whose CUDA runtime requires a newer driver can fail when CUDA initializes, often with an error such as “CUDA driver version is insufficient for CUDA runtime version.” This is a driver/runtime compatibility failure, before model code or a PyTorch layer operation can execute. Install a compatible driver or a PyTorch wheel built for a runtime supported by the driver.
2. This T4 is `sm_75`. A binary that contains only `sm_90` machine code has no compatible kernel for this GPU and normally fails when launching the kernel with “no kernel image is available for execution on the device.” A build that also includes compatible PTX could be JIT-compiled instead; the `sm_90`-only case cannot run on this T4.

## Evidence

- GPU fingerprint: [`results/env.json`](../../results/env.json)
- Baseline and optimized runs: [`results/s1/`](../../results/s1/)
- Selected serving measurement: [`results/s1.json`](../../results/s1.json)
- Laptop fingerprint: [`results/local.json`](../../results/local.json)
