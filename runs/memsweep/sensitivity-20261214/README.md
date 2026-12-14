# Inkling 2 Mini Pi · RAM sensitivity on the 24 GB M5

14 December 2026 · [Figure](sensitivity.pdf) · [Measured summary](summary.csv) · [Time and RAM projections](costs.csv)

## Design

Fresh offline Splash 1.8.1 processes on port 8092, using the project's APEX and UD Pi recipes, 65,521 context, DFlash2, temperature 0 and the existing automatic cache setting. The first eight starts cover 13.25, 14, 14.5 and 15 GiB per model. The next eight reverse that order to reduce linear drift. Any remaining probes are exploratory and excluded from the connecting lines. [Launch order and prompts](sweep.py) · [Requests](raw.csv) · [Launch summaries](launches.csv).

Each start used a 64-token warmup, a 384-token arithmetic generation from membench.py, then two 320-token responses to the same AR(1) programming prompt. The second coding request can reuse the prompt prefix. Generated code was neither executed nor graded. This measures the start of a response, including thinking. It cannot characterize all the contexts and tool calls in a full coding session.

- HTTP throughput divides reported completion tokens by elapsed client time. Coding throughput pools both requests per launch. Summary columns average launch measurements. The arithmetic result is a separate sensitivity check. Earlier sweeps are excluded.
- Decode throughput uses the server's logged tokens per second, pooling requests by decode time. Estimated relative speed uses geometric means of launch rates at each budget divided by the same model at 14G. Two starts per main setting are enough to expose drift, insufficient for precise small effects. Greedy generations can vary under Splash's speculative decoding.
- Memory is the final Splash memory_actual.current_bytes divided by 2³⁰. The peak column uses its peak_bytes field. The model's resident expert fraction comes from the post-run counters or the explicit full-load message in the startup log. Total process footprint, OS pressure, other programs and swap are separate quantities. The memory cap is a ceiling.
- The memory efficiency metric is HTTP coding tokens per second per allocated GiB. Allocation × elapsed seconds gives GiB-seconds. It represents memory occupied over time, distinct from bandwidth in GiB/s. Use budget_gib_hours instead for the cost of reserving the entire cap.

## Translating to the archived screens

[Baseline data](baseline.csv) came from the saved 14G answer headers. Each ts matched its file mtime within one second. The checker-enabled arms also reconcile exactly against the Splash logs in ~/Library/Logs/inkling-code/ (file stamps in baseline.csv). APEX had 110 requests and 181,281 completion tokens. UD had 107 and 137,926. Summed question times exclude boots, grading and gaps. No coding suite was rerun.

For each model let T be its saved wall seconds and D the sum of output tokens divided by reported decode rate for each historical request. The measured 14G checker runs give D ≈ 3,488 s of 3,588 s for APEX and 2,575 s of 2,655.6 s for UD. For the blind arms only, borrow the same model's checker-enabled D/T fraction. UD blind covers 11 questions, so its total is partial.

At a cap with relative coding decode rate r, estimate seconds as T − D + D/r. This keeps tool time, prompt processing and overhead fixed. It assumes the same token count, work and stopping decisions. With median questions lasting minutes and only 320 tokens per probe, differences in prompt length, cache growth, thermal state, tool use or token mix may change the result. The RAM cost multiplies those seconds by the short-probe allocation as a proxy for the historical mean. It is an estimate even at 14G.

For each nondefault cap, seconds_saved_per_extra_cap_gib is (T14 − Tcap)/(cap − 14). Positive values mean higher caps saved time over that interval. A small or negative value can reflect normal run variation. The denominator is the change in the configured ceiling, which remains well defined when actual allocation plateaus.

## Rebuild without inference

From this directory run `micromamba run -n inkling python summarize.py` and `micromamba run -n inkling python plot.py`. The raw data and server logs are retained. The capture script uses exclusive creation to protect these measurements.
