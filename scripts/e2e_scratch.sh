#!/bin/bash
# Scratch-DB end-to-end test: offers, discount student, enquiry flow, promote, year list. Production DB untouched.
set -u
sudo -u postgres dropdb --if-exists cims_scratch
sudo -u postgres createdb -O cims cims_scratch || exit 1
sudo -u postgres pg_dump -Fc cims_db | sudo -u postgres pg_restore -d cims_scratch --no-owner --role=cims 2>&1 | tail -2
cd ~/cims_backend
URL=$(sed 's#/cims_db#/cims_scratch#' ~/.cims_local_db_url)
DATABASE_URL="$URL" nohup venv/bin/uvicorn app.main:app --port 8001 > /tmp/scratch.log 2>&1 &
PID=$!; sleep 6
B=localhost:8001; H="Content-Type: application/json"
J() { python3 -c "import sys,json; d=json.load(sys.stdin); print($1)"; }
T=$(curl -s -H "$H" -d '{"username":"admin","password":"admin"}' $B/api/auth/login | J 'd["access_token"]')
A="Authorization: Bearer $T"
p() { curl -sL -H "$A" -H "$H" -X "$1" "$B$2" ${3:+-d "$3"}; }
ok() { echo "$1: $2"; }
ok years "$(p GET /api/academic-years/ | J '[y["label"] for y in d]')"
PCT=$(p POST /api/offers/ '{"name":"T10","offer_type":"percent","value":10}' | J 'd["id"]')
FLAT=$(p POST /api/offers/ '{"name":"T500","offer_type":"flat","value":500}' | J 'd["id"]')
ok offers "pct=$PCT flat=$FLAT"
BID=$(p GET "/api/batches/?academic_year=2026-2027" | J 'd[0]["id"]')
S=$(p POST /api/students/ "{\"roll_number\":\"T1\",\"name\":\"Scratch One\",\"contact_number\":\"9000000001\",\"total_fees\":9000,\"batch_id\":$BID,\"payment_mode\":\"One-time\",\"offer_id\":$PCT,\"discount_amount\":1000,\"academic_year\":\"2026-2027\"}")
echo "$S" | J '"student net=%s disc=%s offer=%s"%(d["total_fees"],d["discount_amount"],d["offer_id"])'
SID=$(echo "$S" | J 'd["id"]')
# enquiry flow
E=$(p POST /api/enquiries/ '{"child_name":"Enq T","contact_number":"9000000002","academic_year":"2026-2027","offer_id":'$FLAT'}' | J 'd["id"]')
ok lost-without-reason "$(p PUT /api/enquiries/$E '{"status":"lost"}' | head -c 120)"
ok followup "$(p POST /api/enquiries/$E/followup '{"note":"called","status":"contacted"}' | J 'd["status"]')"
ok dup-check "$(p GET '/api/enquiries/check?phone=9000000001')"
ok convert "$(p PUT /api/enquiries/$E '{"status":"converted"}' | J 'd["status"]')"
# promote
ok copy-one "$(p POST /api/batches/copy-year "{\"from_academic_year\":\"2026-2027\",\"to_academic_year\":\"2028-2029\",\"batch_ids\":[$BID]}" | J 'len(d)')"
ok batches-2028 "$(p GET '/api/batches/?academic_year=2028-2029' | J 'len(d)')"
NB=$(p GET '/api/batches/?academic_year=2028-2029' | J 'd[0]["id"]')
ok promote-wrong-batch "$(p POST /api/students/$SID/promote "{\"to_academic_year\":\"2028-2029\",\"batch_id\":$BID,\"total_fees\":9000,\"payment_mode\":\"One-time\"}" | head -c 100)"
ok promote "$(p POST /api/students/$SID/promote "{\"to_academic_year\":\"2028-2029\",\"batch_id\":$NB,\"total_fees\":9500,\"payment_mode\":\"One-time\"}" | J '(d["academic_year"],d["total_fees"],d["batch_id"]==%s)' | sed "s/%s/$NB/")"
ok promote-twice "$(p POST /api/students/$SID/promote "{\"to_academic_year\":\"2028-2029\",\"batch_id\":$NB,\"total_fees\":9500,\"payment_mode\":\"One-time\"}" | head -c 100)"
kill $PID; sudo -u postgres dropdb cims_scratch; echo cleaned
