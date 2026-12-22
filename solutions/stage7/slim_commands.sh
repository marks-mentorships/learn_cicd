set -e
cd warehouse
dbt build --target prod --quiet

mkdir -p ../prod-state
cp target/manifest.json ../prod-state/

cp ../change/city_revenue.sql models/marts/city_revenue.sql

dbt build --target ci --select state:modified+ --defer --state ../prod-state
