# vLLM-Omni deploy configs

Deploy configs (`vllm serve MODEL --omni --deploy-config FILE`) for the tutorial *Explore multi-modalities with text, audio, image and video generation models using vLLM-Omni*, on one AMD Instinct™ MI300X GPU with vLLM-Omni 0.34. The tutorial notebook downloads these files into its `deploy_configs/` folder.

| File | Model | Share of the GPU (`gpu_memory_utilization`) |
|---|---|---|
| `qwen3_omni_config.yaml` | `Qwen/Qwen3-Omni-30B-A3B-Instruct` | 0.40 + 0.07 + 0.03 (Thinker, Talker, Code2Wav) |
| `flux3_config.yaml` | `black-forest-labs/flux-3-image-klein` | 0.13 |
| `ltx25_config.yaml` | `Lightricks/LTX-2.5-Diffusers` | 0.46 |

The three shares add up to 1.09 of the GPU, so LTX-2.5 and FLUX.3 take turns with Sleep/Wake (`--enable-sleep-mode`, `/v1/omni/sleep`, `/v1/omni/wakeup`), while Qwen3-Omni stays awake.

`qwen3_omni_config.yaml` inherits vLLM-Omni's shipped `qwen3_omni_moe.yaml` through `base_config`. vLLM-Omni resolves a relative `base_config` next to the overlay file, so the path must be absolute: replace `${OMNI_DEPLOY_DIR}` with the `deploy` folder of your vLLM-Omni installation (the notebook does this for you).
