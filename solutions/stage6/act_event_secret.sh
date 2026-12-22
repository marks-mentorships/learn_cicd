set -e
export BOOKING_API_TOKEN="practice-token-123"

act push --trust-project-actrc -W .github/workflows/api.yml -j api -s BOOKING_API_TOKEN
