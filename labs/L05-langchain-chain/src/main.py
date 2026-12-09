"""Press Run with this file open: one reply, then the five claims of the folder, counted."""
from chain import ClaimInfo, make_claim_chain, make_reply_chain, triage_claims, count_by, urgent_orders
from fakes import ClaimReader, reply_model

reply = make_reply_chain(reply_model())
print(reply.invoke({"customer": "Aisha Rahman", "email": "My KP-200 hums when I start it. What should I check?"}))
print()

results = triage_claims(make_claim_chain(ClaimReader()))
for r in results:
    print(r)
print()
print("By urgency:", count_by(results, "urgency"))
print("Urgent orders:", urgent_orders(results))
