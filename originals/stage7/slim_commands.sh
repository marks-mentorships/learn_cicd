# Exercise: Build one changed model
#
# Goal: build only what changed, and read everything else from production.
#
# The script builds production first. Then it puts a changed city_revenue model
# in place, the way a pull request would. Fill in the two TODOs:
#   1. save the manifest of the production build in a folder named prod-state,
#      next to the warehouse folder. Do it before the model changes.
#   2. with the target ci, build the changed models and everything after them.
#      Read the models you do not build from production.
#
# Try it:
#     uv run cicd-lab slim_commands
#     cd playground/slim_commands && bash slim_ci.sh
# Check it: press v in cicd-learn.

set -e
cd warehouse
dbt build --target prod --quiet

# TODO 1: keep a copy of target/manifest.json in ../prod-state

cp ../change/city_revenue.sql models/marts/city_revenue.sql

# TODO 2: build only what changed, in the ci target
dbt build --target ci
