#Parallel FIFO (E1): 1.55× faster (0.36 s vs 0.56 s)
bash scripts/demos/live_compare.sh --scenario sign-plan --method parallel --trials 3

#Critical Path (E2): 1.32× faster (0.38 s vs 0.50 s)
bash scripts/demos/live_compare.sh --scenario sign-plan --method critical-path --trials 3

#Fixed Speculation (E4): 1.55× faster (1.08 s vs 1.67 s)
bash scripts/demos/live_compare.sh --scenario speculation --method fixed-speculation --trials 3

#E5 baseline: 1.27× faster (0.39 s vs 0.49 s)
bash scripts/demos/live_compare.sh --scenario sign-plan --method e5-baseline --trials 3

#E5 optimized: 1.35× faster (1.23 s vs 1.66 s)
bash scripts/demos/live_compare.sh --scenario speculation --method e5-optimized --trials 3


#E5 further: 1.34× faster in both scenarios (sign-plan 0.37 s vs 0.49 s; speculation 1.24 s vs 1.66 s)
bash scripts/demos/live_compare.sh --scenario speculation --method e5-further --trials 3


# 1. CountQA (counting), 2 workers — done
bash scripts/demos/live_compare.sh --dataset CountQA --example 315 --workers 2 --method sequential,parallel,critical-path,e5-further

# 2. Same example, 3 workers — done
bash scripts/demos/live_compare.sh --dataset CountQA --example 315 --workers 3 --method sequential,parallel,critical-path,e5-further

# 3. MMSI-Bench (multi-image spatial), 2 workers — running now
bash scripts/demos/live_compare.sh --dataset MMSIBench_wo_circular --example 222 --workers 2 --method parallel,planning,fixed-speculation,e5-optimized,e5-further

# 4. V* (small details), 3 workers — queued
bash scripts/demos/live_compare.sh --dataset VStarBench --example 10 --workers 3 --method parallel,critical-path,e5-further

# Every method at once:
bash scripts/demos/live_compare.sh --dataset CountQA --example 315 --workers 3 --method all