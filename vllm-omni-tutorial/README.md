# vLLM-Omni tutorial files

Supplementary files for the tutorial *Explore multi-modalities from image/video generation models to robot models with vLLM-Omni*, on one AMD Instinct™ MI300X GPU with vLLM-Omni 0.34. The tutorial notebook downloads them, pinned to one commit, so they cannot change under it.

## `server_utils.py`

Helpers the notebook imports to run its model servers:

| Helper | What it does |
|---|---|
| `ensure_server(command, url, log_path)` | Starts a server in the background (unless `url` already answers), shows how long it has been loading and the last lines of its log, and returns once `url` answers. Raises with the end of the log if the server exits or is not ready in time. |
| `stop_server(server)` | Stops a server started by `ensure_server`, and every process it started. |
| `server_is_up(url)` | `True` if `url` answers. |
| `log_tail(path)` | The last few lines of a log, without colour codes or progress-bar redraws. |

## `deploy_configs/`

Deploy configs (`vllm serve MODEL --omni --deploy-config FILE`). The notebook downloads them into its own `deploy_configs/` folder.

| File | Model | Share of the GPU (`gpu_memory_utilization`) |
|---|---|---|
| `qwen3_omni_config.yaml` | `Qwen/Qwen3-Omni-30B-A3B-Instruct` | 0.40 + 0.07 + 0.03 (Thinker, Talker, Code2Wav) |
| `flux3_config.yaml` | `black-forest-labs/flux-3-image-klein` | 0.13 |
| `ltx25_config.yaml` | `Lightricks/LTX-2.5-Diffusers` | 0.46 |

`qwen3_omni_config.yaml` also sets `duplex_session.history_ms_per_token: 383`: when you talk over a spoken answer in a full-duplex session, vLLM-Omni then keeps the part you heard in the conversation (the client reports how long the answer played with `playback.ack`), so Qwen3-Omni can carry on from where you interrupted it. Without it, a cut-off answer is kept empty.

The three shares add up to 1.09 of the GPU, so LTX-2.5 and FLUX.3 take turns with Sleep/Wake (`--enable-sleep-mode`, `/v1/omni/sleep`, `/v1/omni/wakeup`), while Qwen3-Omni stays awake.

`qwen3_omni_config.yaml` inherits vLLM-Omni's shipped `qwen3_omni_moe.yaml` through `base_config`. vLLM-Omni resolves a relative `base_config` next to the overlay file, so the path must be absolute: replace `${OMNI_DEPLOY_DIR}` with the `deploy` folder of your vLLM-Omni installation (the notebook does this for you).
