#!/bin/bash
# Overnight experiment runner — launches all remaining experiments sequentially.
# Each run uses --resume so it's safe to restart if interrupted.

set -e

API_KEY="uDoBs3VByA5oHfZWILwHKbfC7eW4qG61eFPoAxkDGnf6mvwG"
BASE_URL="https://apis.huit.harvard.edu/ais-openai-direct/v2"
COMMON="--provider openai --api-key $API_KEY --base-url $BASE_URL --x-api-key --temperature 1.0 --resume"

echo "=== Overnight experiment batch started at $(date) ==="

# 1. Resume gpt-4.1 if anything is incomplete
echo ""
echo ">>> [1/8] Resuming gpt-4.1 (all conditions) ..."
python run_experiment.py --model gpt-4.1 --conditions all --output-dir results/gpt4.1 $COMMON || true

# 2. Resume gpt-5.4-mini if anything is incomplete
echo ""
echo ">>> [2/8] Resuming gpt-5.4-mini (all conditions) ..."
python run_experiment.py --model gpt-5.4-mini --conditions all --output-dir results/gpt5.4-mini $COMMON || true

# 3. gpt-4o — fills the mid-tier gap between gpt-4o-mini and gpt-4.1
echo ""
echo ">>> [3/8] Running gpt-4o (all conditions) ..."
python run_experiment.py --model gpt-4o --conditions all --output-dir results/gpt4o $COMMON || true

# 4. gpt-5.4 — frontier model, full size
echo ""
echo ">>> [4/8] Running gpt-5.4 (all conditions) ..."
python run_experiment.py --model gpt-5.4 --conditions all --output-dir results/gpt5.4 $COMMON || true

# 5. gpt-4o-mini at temperature=0 — deterministic baseline
echo ""
echo ">>> [5/8] Running gpt-4o-mini temp=0 (PD conditions only) ..."
python run_experiment.py --model gpt-4o-mini \
  --conditions pd_d02 pd_d05 pd_d08 pd_control pd_typeII_q09_d06 pd_typeI_q09_d06 \
  --output-dir results/gpt4o-mini-temp0 \
  --provider openai --api-key $API_KEY --base-url $BASE_URL --x-api-key --temperature 0.0 --resume || true

# 6. gpt-4.1 at temperature=0 — is it still 100% defect when deterministic?
echo ""
echo ">>> [6/8] Running gpt-4.1 temp=0 (PD conditions only) ..."
python run_experiment.py --model gpt-4.1 \
  --conditions pd_d02 pd_d05 pd_d08 pd_control pd_typeII_q09_d06 pd_typeI_q09_d06 \
  --output-dir results/gpt4.1-temp0 \
  --provider openai --api-key $API_KEY --base-url $BASE_URL --x-api-key --temperature 0.0 --resume || true

# 7. gpt-5.4 at temperature=0 — frontier deterministic
echo ""
echo ">>> [7/8] Running gpt-5.4 temp=0 (PD conditions only) ..."
python run_experiment.py --model gpt-5.4 \
  --conditions pd_d02 pd_d05 pd_d08 pd_control pd_typeII_q09_d06 pd_typeI_q09_d06 \
  --output-dir results/gpt5.4-temp0 \
  --provider openai --api-key $API_KEY --base-url $BASE_URL --x-api-key --temperature 0.0 --resume || true

# 8. gpt-5.5 — latest and most capable, Tier 1 only (may be expensive)
echo ""
echo ">>> [8/8] Running gpt-5.5 (Tier 1 only — cost check) ..."
python run_experiment.py --model gpt-5.5 --conditions tier1 --output-dir results/gpt5.5 $COMMON || true

echo ""
echo "=== Overnight batch finished at $(date) ==="

# Print quota remaining
echo ""
echo ">>> Final quota check:"
curl -s 'https://apis.huit.harvard.edu/ais-openai-direct/v2/apigee/quota' \
  --header "X-Api-Key: $API_KEY" 2>&1
echo ""
