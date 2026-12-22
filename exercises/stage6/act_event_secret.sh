# Exercise: Choose the event and pass a secret
#
# Goal: run one job of .github/workflows/api.yml with act, the way a push would.
#
# Complete the last line so that act:
#   1. runs the push event (the workflow also listens to pull_request)
#   2. uses only the file .github/workflows/api.yml
#   3. runs only the job `api`
#   4. passes the secret BOOKING_API_TOKEN. The value is already in an
#      environment variable. Give act the name only, so that the value does not
#      end up in your shell history.
#
# Keep --trust-project-actrc: it lets act read this repo's .actrc.
# No Docker? Press s to skip.
#
# Try it:
#     uv run cicd-lab act_event_secret
#     cd playground/act_event_secret && bash run_act.sh
# Check it: press v in cicd-learn.

set -e
export BOOKING_API_TOKEN="practice-token-123"

act pull_request --trust-project-actrc
